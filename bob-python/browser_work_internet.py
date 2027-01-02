"""Playwright chat test. Synthetic public pages, actual app and Chromium UI."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parent
SERVER = r'''
import os, gui, public_web, web_search, docs_discovery

def no_search(*args, **kwargs):
    raise AssertionError("Unexpected search")

def read(url):
    expected = ["https://example.org/bob-" + key for key in os.environ["BOB_QA_READS"]]
    if len(calls) >= len(expected) or url != expected[len(calls)]:
        raise AssertionError("Unexpected read")
    calls.append(url)
    amount = "8 GB" if url.endswith("-b") else "4 GB"
    title = "" if url.endswith("-a") else "<title>Program wykorzystuje 91 GB na dysku.</title>"
    additional = "<p>Instalacja wymaga 24 GB na dysku.</p>" if url.endswith("-b") else ""
    html = (title + "<p hidden>Program wymaga co najmniej 99 GB wolnej pamięci RAM.</p>"
            + "<p>Program wymaga co najmniej " + amount + " wolnej pamięci RAM.</p>" + additional)
    return public_web.extract(html.encode(), url)

calls = []
gui.public_status = lambda: True
public_web.read_url = read
web_search.search = no_search
docs_discovery.fetch = no_search
gui.main()
if len(calls) != len(os.environ["BOB_QA_READS"]):
    raise AssertionError("Wrong number of page reads")
'''


def verify(url, cases, audit):
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=(os.environ.get("BOB_QA_BROWSER") or shutil.which("chromium")
                             or shutil.which("google-chrome")),
            headless=True,
        )
        try:
            page = browser.new_page(viewport={"width": 480, "height": 920})
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("dialog", lambda dialog: dialog.accept())
            page.goto(url)
            for i, case in enumerate(cases):
                page.locator("#chat-input").fill(case["input"])
                page.locator("#chat-send").click()
                chat = page.locator("#chat-history .bubble")
                expect(chat).to_have_count((i + 1) * 2, timeout=30000)
                expect(chat.last).to_contain_text(case["expect"])
                expect(page.locator("#chat-send")).to_be_enabled()
                expect(chat.last).not_to_contain_text("99 GB")
                if i == 0 or (audit and case["input"] in ("Czy zrodla S2 i S1 sie zgadzaja?", "Porownaj wiarygodnosc S1 i S2")):
                    expect(chat.last).to_contain_text("Program wymaga co najmniej 4 GB")
                    expect(chat.last).to_contain_text("Program wymaga co najmniej 8 GB")
                    expect(chat.last).not_to_contain_text("Źródła różnią się podaną wartością.")
                    expect(chat.last).not_to_contain_text("Ta sama wartość w różnym zapisie.")
                if audit and i:
                    expect(chat.last).not_to_contain_text("91 GB")
                    expect(page.locator("#work-preview")).to_be_hidden()
                    expect(chat.last.locator("button")).to_have_count(2)
                    if "cytat" in case["input"]:
                        expect(chat.nth(i * 2)).to_contain_text("treść pomijam w historii")
                        expect(chat.nth(i * 2)).not_to_contain_text("Program wymaga")
                        expect(chat.nth(i * 2)).not_to_contain_text("Instalacja wymaga")
                    if case["input"] in ("Czy zrodla S2 i S1 sie zgadzaja?", "Porownaj wiarygodnosc S1 i S2"):
                        expect(chat.last).to_contain_text("z jednej witryny")
                        expect(chat.last).to_contain_text("[S1] https://example.org/bob-a")
                        expect(chat.last).to_contain_text("[S2] https://example.org/bob-b")
                        expect(chat.last).to_contain_text("• „Program wymaga co najmniej 4 GB")
                        expect(chat.last).to_contain_text("• „Program wymaga co najmniej 8 GB")
                        expect(chat.last).not_to_contain_text("24 GB")
                    if i == 2:
                        expect(chat.last).to_contain_text("Nie znalazłem tego cytatu")
                    if case["input"] == "Porownaj zrodla pod katem 4 GB":
                        expect(chat.last).to_contain_text("Program wymaga co najmniej 4 GB")
                        expect(chat.last).not_to_contain_text("8 GB")
                    if case["input"].startswith("Znajdz w zrodle S2"):
                        expect(chat.last).to_contain_text("Źródło S2")
                        expect(chat.last).not_to_contain_text("4 GB")
                    continue
                if i < 2:
                    expect(chat.last.locator("button")).to_have_count(2)
                    page.locator("#work-preview summary").click()
                    expect(page.locator("#work-preview-address")).to_have_text(
                        "https://example.org/bob-" + "bc"[i])
                    expect(page.locator("#work-preview-body")).to_contain_text(
                        "8 GB" if i == 0 else "4 GB")
                    expect(page.locator("#work-preview-body")).to_contain_text("Próba 2/2 · źródło [S2]")
                    expect(page.locator("#work-preview-body")).to_contain_text("Pasują wszystkie hasła (2/2)")
                    page.locator("#work-preview-prev").click()
                    expect(page.locator("#work-preview-address")).to_have_text(
                        "https://example.org/bob-a")
                    expect(page.locator("#work-preview-body")).to_contain_text("4 GB")
                    expect(page.locator("#work-preview-body")).to_contain_text("Próba 1/2 · źródło [S1]")
                elif i == 2:
                    expect(chat.last).to_contain_text("https://example.org/bob-c")
                    expect(page.locator("#work-preview")).to_be_hidden()
                elif i == 3:
                    expect(page.locator("#work-preview")).to_be_hidden()
                    expect(chat.last.locator("button")).to_have_count(0)
                    expect(chat.last).not_to_contain_text("[S1]")
            page.locator("#tools-toggle").click()
            page.locator("#close").click()
            expect(page.locator("body")).to_contain_text("Agent zakończony")
            if errors:
                raise AssertionError(errors)
        finally:
            browser.close()


def main():
    audit = "--zrodla" in sys.argv
    suite = "zrodla" if audit else "internet"
    cases = json.loads((ROOT.parent / f"qa-work/{suite}.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as td:
        env = dict(os.environ, HOME=td, USERPROFILE=td, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
        env["BOB_QA_READS"] = "ab" if audit else "abac"
        proc = subprocess.Popen(
            [sys.executable, "-c", SERVER, "--project", td, "--port", "18081",
             "--memory", str(Path(td) / "memory.sqlite"), "--no-browser", "--photo-only"],
            env=env, cwd=ROOT, stdout=subprocess.PIPE, text=True, encoding="utf-8")
        try:
            url = proc.stdout.readline().strip().partition("adres: ")[2]
            if not url.startswith("http://127.0.0.1:"):
                raise RuntimeError("The local test chat did not start.")
            verify(url, cases, audit)
            if proc.wait(timeout=20):
                raise RuntimeError("Chat fixture validation failed.")
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=10)
        print("PASS Chromium", suite, len(cases), "chat turns with", len(env["BOB_QA_READS"]), "reads")


if __name__ == "__main__":
    main()
