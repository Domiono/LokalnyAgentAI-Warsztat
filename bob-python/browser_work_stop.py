"""Actual chat stream, browser disconnect and restart. Synthetic pages only."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parent
SERVER = r'''
import os, socket, time
from pathlib import Path
import gui, public_web, web_search, docs_discovery, research_stop059

signals = Path(os.environ["BOB_QA_SIGNALS"])
calls = []
def no_search(*args, **kwargs):
    raise AssertionError("Unexpected search")

def read(url):
    key = url.rsplit("/", 1)[-1]
    expected = "abccdefgxyddd"
    if len(calls) >= len(expected) or key != expected[len(calls)] or url != "https://example.org/" + key:
        raise AssertionError("Unexpected page read")
    calls.append(key)
    if key in "xy":
        raise socket.gaierror("Synthetic outage")
    if key == "d" and calls.count("d") == 2:
        raise public_web.IncompleteDocument("Synthetic early EOF")
    if key in "fg" or (key == "c" and calls.count("c") == 1) or (key == "d" and calls.count("d") == 3):
        (signals / ("reading-" + key)).touch()
        until = time.monotonic() + 20
        while time.monotonic() < until:
            try:
                research_stop059.check()
            except research_stop059.Cancelled:
                (signals / ("stopped-" + key)).touch()
                raise
            time.sleep(.025)
        raise AssertionError("Stream closure was not seen on the server")
    amount = {"a":4, "b":8, "c":6, "d":12, "e":16}[key]
    if key == "d" and calls.count("d") == 4:
        amount = 14
    html = "<p>Program wymaga co najmniej %d GB wolnej pamięci RAM.</p>" % amount
    return public_web.extract(html.encode(), url)

gui.public_status = lambda: True
public_web.read_url = read
web_search.search = no_search
docs_discovery.fetch = no_search
gui.main()
if "".join(calls) != "abccdefgxyddd":
    raise AssertionError("Unexpected read count or order")
'''


def wait_signal(signals, key):
    until = time.monotonic() + 15
    while time.monotonic() < until:
        if (signals / key).exists():
            return
        time.sleep(.05)
    raise AssertionError("Missing signal " + key)


def compare(first, second):
    return f"Porownaj strony https://example.org/{first} i https://example.org/{second} na temat program RAM"


def exercise(browser, url, signals):
    errors = []

    def open_chat():
        page = browser.new_page(viewport={"width": 480, "height": 920})
        page.on("pageerror", lambda e: errors.append(type(e).__name__))
        page.on("dialog", lambda d: d.accept())
        try:
            page.goto(url)
        except Exception:
            raise RuntimeError("The local test chat could not be opened.") from None
        return page

    page = open_chat()

    def send(prompt, expected=None):
        page.locator("#chat-input").fill(prompt)
        page.locator("#chat-send").click()
        if expected is not None:
            expect(page.locator("#chat-history .bubble").last).to_contain_text(expected, timeout=15000)
            expect(page.locator("#chat-send")).to_be_enabled()
            expect(page.locator("#research-stop")).to_be_hidden()

    def stop(key, double=False):
        wait_signal(signals, "reading-" + key)
        button = page.locator("#research-stop")
        expect(button).to_be_visible()
        expect(page.locator("#chat-send")).to_be_disabled()
        if double:
            button.dblclick()
        else:
            button.click()
        wait_signal(signals, "stopped-" + key)
        expect(page.locator("#chat-send")).to_be_enabled(timeout=15000)
        expect(button).to_be_hidden()
        expect(page.locator("#work-preview")).to_be_hidden()
        last = page.locator("#chat-history .bubble").last
        expect(last).to_contain_text("Odczyt przerwany.")
        expect(last.locator("button")).to_have_count(0)
        expect(last).not_to_contain_text("https://")

    expect(page.locator("#research-stop")).to_be_hidden()
    send(compare("a", "b"), "[S1] 4 GB, [S2] 8 GB")
    send(compare("c", "d"))
    stop("c", double=True)
    expect(page.locator("#chat-history .bubble")).to_have_count(4)
    send("Wroc do ostatniego wyszukiwania", "Wróciłem do ostatniego zachowanego researchu")
    expect(page.locator("#chat-history .bubble").last).to_contain_text("https://example.org/b")
    send(compare("c", "d"), "[S1] 6 GB, [S2] 12 GB")
    expect(page.locator("#chat-history .bubble").last).not_to_contain_text("https://example.org/b")
    send(compare("e", "f"))
    wait_signal(signals, "reading-f")
    page.locator("#work-preview summary").click()
    expect(page.locator("#work-preview-body")).to_contain_text("16 GB")
    page.locator("#work-preview-pause").click()
    expect(page.locator("#work-preview-pause")).to_contain_text("Wznów podgląd")
    stop("f")
    send("Wroc do ostatniego wyszukiwania", "Wróciłem do ostatniego zachowanego researchu")
    expect(page.locator("#chat-history .bubble").last).to_contain_text("https://example.org/d")
    expect(page.locator("#chat-history .bubble").last).not_to_contain_text("16 GB")
    send(compare("g", "h"))
    wait_signal(signals, "reading-g")
    page.close()
    wait_signal(signals, "stopped-g")
    page = open_chat()
    expect(page.locator("#chat-history .bubble").last).to_contain_text("Odczyt przerwany.")
    expect(page.locator("#work-preview")).to_be_hidden()
    send("Przelicz 200 bar na MPa", "200 bar = 20 MPa.")
    send("Wroc do ostatniego wyszukiwania", "Wróciłem do ostatniego zachowanego researchu")
    expect(page.locator("#chat-history .bubble").last).to_contain_text("https://example.org/d")
    expect(page.locator("#chat-history .bubble")).to_have_count(18)
    send(compare("x", "y"), "Nie odczytałem example.org (brak adresu serwera).")
    latest = page.locator("#chat-history .bubble").last
    expect(latest).not_to_contain_text("12 GB")
    expect(latest).to_contain_text("Wróć do ostatnich potwierdzonych źródeł")
    expect(latest.locator("a")).to_have_count(0)
    send("Wroc do ostatniego wyszukiwania", "Nie ma potwierdzonego researchu do wznowienia")
    send("Wroc do ostatnich potwierdzonych zrodel", "Przywróciłem wcześniejsze źródła")
    expect(latest).to_contain_text("mogą dotyczyć innego pytania")
    expect(latest).to_contain_text("[S2] https://example.org/d")
    expect(latest).to_contain_text("12 GB")
    send("Odswiez zrodlo S2", "niepełna odpowiedź serwera")
    expect(latest).to_contain_text("Zachowuję poprzednie fragmenty")
    expect(latest).not_to_contain_text("Nowy:")
    send("Odswiez zrodlo S2")
    stop("d", double=True)
    send("Pokaz ostatnie potwierdzone zrodla", "Przywróciłem ostatnie potwierdzone odczyty")
    expect(latest).to_contain_text("12 GB")
    send("Odswiez zrodlo S2", "Ponowny odczyt tego samego publicznego źródła")
    expect(latest).to_contain_text("14 GB")
    expect(latest).not_to_contain_text("12 GB")
    expect(page.locator("#chat-history .bubble")).to_have_count(32)
    page.locator("#tools-toggle").click()
    page.locator("#close").click()
    expect(page.locator("body")).to_contain_text("Agent zakończony")
    if errors:
        raise AssertionError(errors)


def main():
    with tempfile.TemporaryDirectory() as td:
        env = dict(os.environ, HOME=td, USERPROFILE=td, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1",
                   BOB_QA_SIGNALS=td)
        proc = subprocess.Popen(
            [sys.executable, "-c", SERVER, "--project", td, "--port", "18081",
             "--memory", str(Path(td) / "memory.sqlite"), "--no-browser", "--photo-only"],
            env=env, cwd=ROOT, stdout=subprocess.PIPE, text=True, encoding="utf-8")
        try:
            url = proc.stdout.readline().strip().partition("adres: ")[2]
            if not url.startswith("http://127.0.0.1:"):
                raise RuntimeError("The local test chat did not start.")
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=(os.environ.get("BOB_QA_BROWSER") or shutil.which("chromium")
                                     or shutil.which("google-chrome")),
                    headless=True,
                )
                try:
                    exercise(browser, url, Path(td))
                finally:
                    browser.close()
            if proc.wait(timeout=20):
                raise RuntimeError("Research stop fixture validation failed.")
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=10)
        print("PASS Chromium: double click, stop after one preview, server disconnect, offline recovery, failed refresh, stop and retry")


if __name__ == "__main__":
    main()
