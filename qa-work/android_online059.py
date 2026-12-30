"""Live Android documentation UI suite. Use on a disposable emulator only.

No test pages are injected. The outage is temporary airplane mode. The test
restores the original network state even if the UI assertion fails.
"""
from contextlib import contextmanager
import re
import shlex
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

from android_controls import adb, tap
from online_research059 import (ASK_PYTHON, BLENDER, COMPARE, GODOT, GODOT_FILES, QUOTE,
                                 REFRESH, RESUME, WARMUP, Evidence, Report, exercise)


DUMP = "/data/local/tmp/bob-online-ui.xml"
APP = "pl.localagent.ai.bob/pl.localagent.ai.MainActivity"


class UiTimeout(TimeoutError):
    """Contains only fixed diagnostic codes, never UI contents."""


class FailedStep(RuntimeError):
    def __init__(self, step, reason):
        super().__init__(step)
        self.step = step
        self.reason = reason


@contextmanager
def stage(name):
    print("DIAG start", name, flush=True)
    try:
        yield
    except FailedStep:
        raise
    except Exception as exc:
        # Never forward an adb command, page contents, editable text or XML.
        reason = str(exc) if isinstance(exc, UiTimeout) else type(exc).__name__
        raise FailedStep(name, reason) from None


def snapshot():
    try:
        adb("shell", "uiautomator", "dump", DUMP, timeout=30)
        raw = adb("exec-out", "cat", DUMP)
        return ET.fromstring(raw)
    finally:
        adb("shell", "rm", "-f", DUMP)


def nodes(root, kind):
    return [n for n in root.iter("node") if n.get("package") == "pl.localagent.ai.bob"
            and n.get("class") == "android.widget." + kind]


def find(root, kind, prefix):
    return next((n for n in nodes(root, kind) if n.get("text", "").startswith(prefix)), None)


def launcher_close(root):
    # The disposable API 35 emulator sometimes shows a Pixel Launcher ANR
    # after boot. Only touch this exact system dialog, never a Bob error.
    system = [n for n in root.iter("node") if n.get("package") == "android"]
    if not any(n.get("text", "").replace("’", "'") == "Pixel Launcher isn't responding" for n in system):
        return None
    return next((n for n in system if n.get("text") == "Close app"
                 and n.get("resource-id") == "android:id/aerr_close"
                 and n.get("enabled") == "true"), None)


def screen(root):
    """Classification only. Do not retain activity names, XML, screenshots or chat text."""
    if launcher_close(root) is not None:
        return "launcher-anr"
    pkgs = {n.get("package") for n in root.iter("node")}
    if "android" in pkgs and any(n.get("resource-id", "").startswith("android:id/aerr_")
                                 for n in root.iter("node")):
        return "system-error-dialog"
    if "pl.localagent.ai.bob" in pkgs:
        edit = find(root, "EditText", "")
        if edit is None:
            return "bob-no-edit"
        if edit.get("enabled") != "true":
            return "bob-edit-disabled"
        if find(root, "Button", "Przerwij odczyt") is not None:
            return "reading"
        if find(root, "Button", "↑") is None:
            return "bob-no-send"
        return "composer"
    if "com.android.systemui" in pkgs:
        return "system-ui"
    if pkgs & {"com.google.android.apps.nexuslauncher", "com.android.launcher3"}:
        return "launcher"
    return "non-bob-view" if pkgs else "empty-hierarchy"


def wait_for(predicate, seconds=25, *, purpose, startup=False):
    started = time.monotonic()
    until = started + seconds
    last, polls, failures = "no-dump", 0, 0
    closed_launcher = False
    while time.monotonic() < until:
        polls += 1
        try:
            root = snapshot()
        except (ET.ParseError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
            failures += 1
            last = "dump-" + type(exc).__name__
        else:
            last = screen(root)
            if startup and last == "launcher-anr" and not closed_launcher:
                print("DIAG startup launcher-anr close-once", flush=True)
                tap(launcher_close(root))
                closed_launcher = True
                time.sleep(2)
                adb("shell", "am", "start", "-W", "-n", APP)
                continue
            if last not in ("system-error-dialog", "launcher-anr"):
                result = predicate(root)
                if result is not None and result is not False:
                    return result
        time.sleep(.45)
    print("DIAG timeout", purpose, "view", last, "polls", polls, "dump-errors", failures,
          "elapsed-ms", round(1000 * (time.monotonic()-started)), flush=True)
    raise UiTimeout(purpose + "-timeout-" + last)


def composer(root):
    edit = find(root, "EditText", "")
    if edit is None or edit.get("enabled") != "true" or find(root, "Button", "↑") is None:
        return None
    return edit


def swipe(root, older):
    areas = nodes(root, "ScrollView")
    if not areas:
        return
    a, b, c, d = map(int, re.findall(r"\d+", areas[0].get("bounds", "")))
    if d - b < 140:
        return
    x = str((a+c)//2)
    top, bottom = str(b+45), str(d-45)
    if not older:
        top, bottom = bottom, top
    adb("shell", "input", "swipe", x, top, x, bottom, "420")
    time.sleep(.5)


def type_request(text):
    if not text.isascii() or not 1 <= len(text) <= 300:
        raise ValueError("Unexpected test prompt")
    edit = wait_for(composer, 50, purpose="composer")
    tap(edit)
    wait_for(lambda root: any(n.get("focused") == "true" for n in nodes(root, "EditText")),
             purpose="input-focus")
    for i in range(0, len(text), 12):
        adb("shell", "input", "text", shlex.quote(text[i:i+12].replace(" ", "%s")))
        time.sleep(.4)

    def complete(root):
        if not any(n.get("text") == text for n in nodes(root, "EditText")):
            return None
        button = find(root, "Button", "↑")
        return button if button is not None and button.get("enabled") == "true" else None

    tap(wait_for(complete, purpose="exact-input-and-submit"))


def finished():
    def ready(root):
        if not nodes(root, "EditText"):
            return None
        for n in nodes(root, "Button"):
            if n.get("text", "").startswith(("Przerwij odczyt", "Przerywam po bieżącej")):
                return None
        return root
    return wait_for(ready, 125, purpose="read-completion")


def current_buttons(root, answer):
    """Previous chat bubbles can still be visible below a short reply."""
    for group in root.iter("node"):
        children = group.findall("node")
        if children and children[0].get("text") == answer:
            return tuple(n.get("text") for n in children[1:]
                         if n.get("text", "").startswith("Otwórz źródło "))
    return ()


def opened_previews(root):
    toggle = find(root, "Button", "Podgląd pracy")
    if toggle is None:
        return [], root
    tap(toggle)
    captured = []
    for _ in range(3):
        current = ""
        previous = None
        # A long preview may fill the whole viewport. Check both the text
        # and the navigation row before deciding that this was the first one.
        for _ in range(6):
            root = snapshot()
            if not current:
                entries = [n.get("text", "") for n in nodes(root, "TextView")
                           if re.search(r"\nhttps://docs\.[^\s]+\n", n.get("text", ""))]
                current = entries[-1] if entries else ""
            previous = find(root, "Button", "Poprzednia")
            if previous is not None and current:
                break
            swipe(root, older=previous is None)
        if current:
            captured.append(current)
        if previous is None or previous.get("enabled") != "true":
            break
        tap(previous)
        time.sleep(.25)
    for _ in range(5):
        toggle = find(root, "Button", "Podgląd pracy")
        if toggle is not None:
            tap(toggle)
            break
        swipe(root, True)
        root = snapshot()
    return captured, snapshot()


def collect(markers, preview=False, cancel=False):
    """Only accept distinctive response text, never editable or prompt text."""
    root = finished()
    previews = []
    controls = set()
    answer = ""

    def inspect(view):
        nonlocal answer
        controls.update(n.get("text") for n in nodes(view, "Button")
                        if n.get("text", "").startswith("Otwórz źródło "))
        choices = [n.get("text", "") for n in nodes(view, "TextView")
                   if any(part in n.get("text", "") for part in markers)]
        if choices and not answer:
            answer = choices[-1]

    inspect(root)
    if cancel and find(root, "Button", "Podgląd pracy") is not None:
        previews.append("Unexpected preview after cancellation")
    if preview:
        # A long reply can push all its source buttons and the preview panel
        # below the viewport. Keep the answer itself before opening that panel.
        for steps in range(5):
            if find(root, "Button", "Podgląd pracy") is not None:
                break
            swipe(root, False)
            root = snapshot()
            inspect(root)
        print("DIAG collapsed", "toggle", find(root, "Button", "Podgląd pracy") is not None,
              "links", len(controls), "scroll-down", steps, flush=True)
        previews, root = opened_previews(root)
    for attempt in range(9):
        inspect(root)
        if answer:
            if cancel:
                controls = current_buttons(root, answer)
            if preview:
                print("DIAG comparison controls", "scroll-steps", attempt, "links", len(controls),
                      "preview-sources", [i for i in (1, 2) if any(f"źródło [S{i}]" in p for p in previews)],
                      flush=True)
            break
        if attempt >= 1:
            swipe(root, True)
        root = snapshot()
    return Evidence(answer, tuple(controls), tuple(previews))


def setting(key):
    return adb("shell", "settings", "get", "global", key).decode().strip()


def profile():
    raw = adb("emu", "network", "status").decode(errors="replace").lower()
    values = []
    for field in ("minimum latency", "maximum latency", "upload speed", "download speed"):
        number = re.search(field + r":\s*(\d+(?:\.\d+)?)", raw)
        values.append(float(number[1]) if number else None)
    return tuple(values)


def cellular():
    # Keep all network details on the disposable emulator. Only inspect the
    # boolean count of validated cellular transports, never their identifiers.
    command = ("dumpsys connectivity | grep 'Transports: CELLULAR' | grep -c 'VALIDATED' || true")
    count = adb("shell", command).strip()
    return count.isdigit() and int(count) > 0


@contextmanager
def latency():
    """Limit a real transfer only on the emulator. No app fixture or HTTP interception."""
    initial = profile()
    low, high, up, down = initial
    wifi = setting("wifi_on")
    # Change only a known, unlimited profile. Preserve custom network settings.
    delay = low == high == 0
    speed = up == down == 0
    restore_wifi = False
    try:
        # New emulators can put Wi-Fi on a different network stack from the
        # emulated cellular connection. Never proceed offline intentionally.
        if (delay or speed) and wifi in ("1", "2") and setting("mobile_data") != "0":
            restore_wifi = True
            adb("shell", "svc", "wifi", "disable")
            for _ in range(8):
                time.sleep(1)
                if cellular():
                    break
            else:
                adb("shell", "svc", "wifi", "enable")
                restore_wifi = False
                time.sleep(6)
        if delay:
            adb("emu", "network", "delay", "1500")
        if speed:
            adb("emu", "network", "speed", "gprs")
        print("DIAG emulator", "profile-before", initial, "during", profile(),
              "using-cellular", restore_wifi, flush=True)
        yield
    finally:
        try:
            if speed:
                adb("emu", "network", "speed", "full")
        finally:
            try:
                if delay:
                    adb("emu", "network", "delay", "none")
            finally:
                if restore_wifi:
                    adb("shell", "svc", "wifi", "enable")
                    time.sleep(5)
        restored = profile() == initial and setting("wifi_on") == wifi
        print("DIAG emulator restored", restored, flush=True)
        if not restored:
            raise RuntimeError("The emulator did not restore its previous network state")


class Android:
    def __init__(self):
        if all(adb("shell", "getprop", name).strip() != b"1"
               for name in ("ro.kernel.qemu", "ro.boot.qemu")):
            raise RuntimeError("Use a disposable emulator")
        if setting("airplane_mode_on") != "0":
            raise RuntimeError("The live suite needs a connected emulator")
        with stage("start-activity"):
            # Native test classes may have run for over a minute since boot.
            adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
            adb("shell", "am", "start", "-W", "-n", APP)
        with stage("startup-chat"):
            wait_for(composer, seconds=65, purpose="initial-composer", startup=True)

    @contextmanager
    def offline(self):
        with stage("network-state"):
            wifi = setting("wifi_on")
        self.disconnected = True
        try:
            with stage("disconnect"):
                adb("shell", "cmd", "connectivity", "airplane-mode", "enable")
                if setting("wifi_on") in ("1", "2"):
                    adb("shell", "svc", "wifi", "disable")
                time.sleep(2)
            yield
        finally:
            self.disconnected = False
            with stage("reconnect"):
                adb("shell", "cmd", "connectivity", "airplane-mode", "disable")
                if wifi in ("1", "2"):
                    adb("shell", "svc", "wifi", "enable")
                time.sleep(6)
                if setting("airplane_mode_on") != "0":
                    raise RuntimeError("Airplane mode restoration failed")

    def outage_seen(self):
        with stage("confirm-disconnect"):
            return setting("airplane_mode_on") == "1" and setting("wifi_on") not in ("1", "2")

    def send(self, text, markers, preview=False):
        name = {WARMUP: "chat-before-network", ASK_PYTHON: "python-document",
                QUOTE: "offline-verified-quote", COMPARE: "two-documented-sources",
                REFRESH: "offline-refusal" if getattr(self, "disconnected", False) else "retry-after-network",
                RESUME: "restore-previous-order"}.get(text)
        if name is None:
            name = "independent-pair" if GODOT_FILES in text else "local-recall"
        with stage(name):
            type_request(text)
            return collect(markers, preview)

    def diagnose(self):
        for number, expected in ((1, BLENDER), (2, GODOT)):
            view = self.send(f"Pokaz odczyt zrodla S{number}",
                             (f"Źródło S{number} z ostatniego wyszukiwania", "Nie ma takiego odczytanego",
                              "Najpierw zadaj pytanie", "Nie potwierdzono zapisanego odczytu"))
            if not view.text:
                outcome = "ui-recall-not-visible"
            elif f"Źródło S{number} z ostatniego wyszukiwania" not in view.text:
                outcome = "no-saved-read"
            elif expected in view.text:
                outcome = "verified-expected-url"
            elif BLENDER in view.text or GODOT in view.text:
                outcome = "verified-other-expected-url"
            else:
                outcome = "saved-but-url-unconfirmed"
            print("DIAG local recall", number, outcome, flush=True)

    def cancel(self, text):
        with stage("cancel-active-read"), latency():
            type_request(text)
            sent = time.monotonic()
            try:
                control = wait_for(lambda root: find(root, "Button", "Przerwij odczyt"), seconds=12,
                                   purpose="stop-control")
            except TimeoutError:
                print("DIAG stop button was not seen before completion", flush=True)
                return Evidence("")
            print("DIAG stop button", "enabled", control.get("enabled") == "true",
                  "after-ms", round(1000 * (time.monotonic() - sent)), flush=True)
            tap(control)
            view = collect(("Odczyt przerwany. Nie zapisałem",), cancel=True)
            print("DIAG stop reply", "length", len(view.text), "controls", len(view.buttons),
                  "previews", len(view.previews), "after-ms", round(1000 * (time.monotonic() - sent)),
                  flush=True)
            return view


def run():
    report = Report("android")
    try:
        with stage("emulator-preflight"):
            driver = Android()
        exercise(driver, report)
    except FailedStep as exc:
        report.step("android-" + exc.step, False, exc.reason)
    except Exception as exc:
        # Keep UI contents, clipboard and diagnostics out of uploaded reports.
        report.step("android-execution", False, type(exc).__name__)
    return report.save()


if __name__ == "__main__":
    sys.exit(run())
