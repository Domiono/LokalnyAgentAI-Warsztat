"""Cold restart checks for the test package on a disposable Android emulator.

Run after android_ui.py kontekst with --with-project to check persisted SAF
access and line navigation. No application data is cleared by this script.
"""
import argparse

from android_controls import adb, capture, node, send_text, wait_for

PACKAGE = "pl.localagent.ai.bob"
ACTIVITY = PACKAGE + "/pl.localagent.ai.MainActivity"


def pid():
    return adb("shell", "pidof", PACKAGE).decode("ascii").strip()


def start(previous=None):
    if previous:
        adb("shell", "am", "force-stop", PACKAGE)
    adb("shell", "am", "start", "-W", "-n", ACTIVITY)
    wait_for(lambda root: any(n.get("class") == "android.widget.EditText" and
                               n.get("package") == PACKAGE for n in root.iter("node")))
    running = pid()
    assert running and running != previous
    print("PASS emulator process", running, flush=True)
    return running


def send(number, text, expected):
    assert text.isascii() and expected not in text
    send_text(text)

    def displayed(root):
        # Use the response *after* this request. A previous matching bubble
        # on the restored screen does not prove a new answer.
        rows = [n.get("text", "") for n in root.iter("node")
                if n.get("class") == "android.widget.TextView" and n.get("package") == PACKAGE]
        for i in reversed(range(len(rows))):
            if rows[i] == text:
                return i + 1 < len(rows) and expected in rows[i + 1]
        return False

    wait_for(displayed, timeout=60)
    capture("android-resume-" + str(number))
    print("PASS latest Android reply", number, expected, flush=True)


def run(with_project):
    if not any(adb("shell", "getprop", key).strip() == b"1"
               for key in ("ro.kernel.qemu", "ro.boot.qemu")):
        raise RuntimeError("Run only on the disposable test emulator")
    current = start()
    send(1, "Zapamietaj, ze mam na imie Iga.", "Zapamiętałem: mam na imie Iga.")
    send(2, "Przelicz 180 l/h na l/min", "180 l/h = 3 l/min.")
    current = start(current)
    send(3, "A 1740?", "1740 l/h = 29 l/min.")
    send("3-reset", "Zacznijmy od nowa", "Zaczynamy od nowa.")
    send(4, "Jak sie nazyawm?", "Masz na imię Iga.")
    send(5, "Zamiast mam na imie Iga, zapamietaj, ze mam na imie Ola.", "Poprawiłem pamięć")
    current = start(current)
    send(6, "Jak mam na imie?", "Masz na imię Ola.")
    send(7, "Zapomnij, ze mam na imie Ola.", "Usunąłem tę informację z pamięci.")
    current = start(current)
    send(8, "Jak sie nazywam?", "Nie mam zapisanego imienia.")
    if with_project:
        node("Projekt: BobQA")
        send(9, "Pokaz wiersze 1-2 w pliku mathdemo.py", "return a + b")
        start(current)
        node("Projekt: BobQA")
        send(10, "Pokaz kolejne wiersze", "Odczyt wierszy 3–4")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--with-project", action="store_true")
    run(parser.parse_args().with_project)
