"""Independent live desktop UI suite on public documentation, with no fixture pages."""
from contextlib import contextmanager
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from playwright.sync_api import expect, sync_playwright

from online_research059 import Evidence, Report, exercise


ROOT = Path(__file__).resolve().parents[1]
# This audit hook does not inject HTML or replace any app API. It denies a new
# outbound TLS socket only during the explicit offline phase, without changing
# the operating system firewall. The local browser connection remains usable.
BOOT = r'''
import errno, ipaddress, os, sys
from pathlib import Path
control = Path(os.environ["BOB_ONLINE_QA"])
def network(event, args):
    if event == "socket.getaddrinfo":
        name = args[0]
        if isinstance(name, str) and name not in (
                "docs.python.org", "docs.blender.org", "docs.godotengine.org", "localhost"):
            try:
                ipaddress.ip_address(name)
            except ValueError:
                raise OSError(errno.EACCES, "Outside QA allowlist")
    if event == "socket.connect" and isinstance(args[1], tuple) and args[1][1] == 443:
        if (control / "offline").exists():
            (control / "outage").touch()
            raise OSError(errno.ENETDOWN, "Test process offline")
sys.addaudithook(network)
import gui
gui.main()
'''


class Desktop:
    def __init__(self, page, folder):
        self.page = page
        self.folder = folder
        self.chat = page.locator("#chat-history .bubble")
        self.send_button = page.locator("#chat-send")
        self.stop_button = page.locator("#research-stop")

    @contextmanager
    def offline(self):
        flag = self.folder / "offline"
        flag.touch()
        try:
            yield
        finally:
            flag.unlink(missing_ok=True)

    def outage_seen(self):
        return (self.folder / "outage").is_file()

    def cancel(self, text):
        return self.send(text, (), cancel=True)

    def send(self, text, markers, preview=False, cancel=False):
        count = self.chat.count()
        self.page.locator("#chat-input").fill(text)
        self.send_button.click()
        if cancel:
            try:
                self.stop_button.click(timeout=6500)
            except Exception:
                # The read may have finished first. Only the explicit stop
                # answer can satisfy the test, never a successful fast read.
                pass
        expect(self.chat).to_have_count(count + 2, timeout=120000)
        expect(self.send_button).to_be_enabled(timeout=20000)
        expect(self.stop_button).to_be_hidden()
        item = self.chat.last
        answer = item.locator("div").first.inner_text()
        buttons = tuple(item.locator("button").all_inner_texts())
        links = tuple((index + 1, link.get_attribute("href"))
                      for index, link in enumerate(item.locator("a").all()))
        previews = []
        panel = self.page.locator("#work-preview")
        if cancel and panel.is_visible():
            previews.append("Unexpected preview after cancellation")
        if preview and panel.is_visible():
            panel.locator("summary").click()
            for _ in range(3):
                address = self.page.locator("#work-preview-address").inner_text()
                body = self.page.locator("#work-preview-body").inner_text()
                if address:
                    previews.append(address + "\n" + body)
                previous = self.page.locator("#work-preview-prev")
                if not previous.is_enabled():
                    break
                previous.click()
        # A visible URL and matching button are both required on desktop.
        return Evidence(answer, buttons if links else (), tuple(previews), links)


def run():
    report = Report("desktop")
    try:
        with tempfile.TemporaryDirectory() as td:
            env = dict(os.environ, HOME=td, USERPROFILE=td, PYTHONUTF8="1",
                       PYTHONDONTWRITEBYTECODE="1", BOB_ONLINE_QA=td)
            proc = subprocess.Popen(
                [sys.executable, "-c", BOOT, "--project", td, "--port", "18081",
                 "--memory", str(Path(td) / "memory.sqlite"), "--no-browser", "--photo-only"],
                env=env, cwd=ROOT / "bob-python", stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
            try:
                address = proc.stdout.readline().strip().partition("adres: ")[2]
                if not address.startswith("http://127.0.0.1:"):
                    raise RuntimeError("chat-not-ready")
                with sync_playwright() as pw:
                    browser = pw.chromium.launch(
                        executable_path=(os.environ.get("BOB_QA_BROWSER") or shutil.which("chromium")
                                         or shutil.which("google-chrome")), headless=True)
                    try:
                        page = browser.new_page(viewport={"width": 480, "height": 920})
                        errors = []
                        page.on("pageerror", lambda _: errors.append(True))
                        page.on("dialog", lambda d: d.accept())
                        page.goto(address)
                        exercise(Desktop(page, Path(td)), report)
                        report.step("browser-no-script-errors", not errors, "script-error")
                        page.locator("#tools-toggle").click()
                        page.locator("#close").click()
                        expect(page.locator("body")).to_contain_text("Agent zakończony")
                    finally:
                        browser.close()
                if proc.wait(timeout=20):
                    raise RuntimeError("chat-exited")
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    proc.wait(timeout=10)
    except Exception as exc:
        # Never log a Playwright call trace containing a private loopback URL.
        report.step("desktop-execution", False, type(exc).__name__)
    return report.save()


if __name__ == "__main__":
    sys.exit(run())
