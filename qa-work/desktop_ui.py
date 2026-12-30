"""Run the desktop chat through Chromium on the same fixtures as Android."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile

from playwright.sync_api import expect, sync_playwright
from scenarios import cases, fixtures, FILE_PAIRS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "result"
WINDOWS = ROOT / "bob-python"


def test_suite(name):
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        fixtures(folder, name)
        env = {**os.environ, "HOME": td, "USERPROFILE": td, "PYTHONUTF8": "1"}
        child = subprocess.Popen(
            [sys.executable, "-c", "import gui;gui.public_status=lambda:True;gui.main()",
             "--project", td, "--port", "18175", "--memory", str(folder/"memory.sqlite"),
             "--no-browser", "--photo-only"],
            cwd=WINDOWS, stdout=subprocess.PIPE, text=True, encoding="utf-8", env=env)
        try:
            url = child.stdout.readline().strip().split("adres: ", 1)[1]
            with sync_playwright() as pw:
                options = {}
                browser = pw.chromium.launch(headless=True, **options)
                page = browser.new_page(viewport={"width": 460, "height": 860})
                page.on("dialog", lambda dialog: dialog.accept())
                page.goto(url)
                for i, row in enumerate(cases(name)):
                    if os.name!="nt" and row.get("linux"):
                        row={**row,"expect":row["linux"]}
                    page.locator("#chat-input").fill(row["input"])
                    page.locator("#chat-send").click()
                    answer = page.locator("#chat-history .bubble").last
                    try:
                        if row.get("exact"):
                            expect(answer).to_have_text(row["expect"], timeout=30000)
                        else:
                            expect(answer).to_contain_text(row["expect"], timeout=30000)
                        expect(page.locator("#chat-send")).to_be_enabled()
                        if name=="ustawienia":
                            import godot_timing059
                            assert "FIXTURE_MARKER_GODOT" not in page.locator("#chat-history").inner_text()
                            assert (folder/"project.godot").read_bytes()==godot_timing059.example()
                        if name=="trace_docs":
                            from trace_fixtures import FILES,MARK
                            assert MARK not in page.locator("#chat-history").inner_text()
                            assert MARK not in page.locator("#work-preview").text_content()
                            assert all((folder/f).read_bytes()==v for f,v in FILES.items())
                        if name=="obrazy" and "000 000 000" in row["input"]:
                            import sqlite3
                            from contextlib import closing
                            with closing(sqlite3.connect(folder/"memory.sqlite")) as db:
                                assert not any("000 000 000" in text for text in db.iterdump())
                            assert "000 000 000" not in page.locator("#chat-history").inner_text()
                            print("PASS private request absent from desktop history and database",flush=True)
                        if row.get("initial_caption"):
                            image=answer.locator("img")
                            expect(image).to_be_visible(timeout=20000)
                            page.wait_for_function("""() => {
                              const bubble=document.querySelector('#chat-history .bubble:last-child');
                              if(!bubble || !bubble.querySelector('img')?.naturalWidth)return false;
                              const stream=document.getElementById("chat-stream").getBoundingClientRect();
                              const caption=bubble.firstElementChild.getBoundingClientRect();
                              return caption.top >= stream.top-2 && caption.bottom <= stream.bottom+2;
                            }""", timeout=10000)
                            print("PASS visible PBR caption",i,flush=True)
                        if row.get("apply"):
                            save=row["apply"]=="save"
                            file=row.get("file","Game.json")
                            ORIGINAL,FIXED=FILE_PAIRS[file]
                            target=folder/file
                            assert target.read_bytes()==(ORIGINAL if save else FIXED)
                            button="Zapisz poprawkę" if save else "Cofnij poprawkę"
                            page.locator("#chat-local").get_by_text(button,exact=True).click()
                            expect(answer).to_contain_text("Zapisano "+file if save else "Cofnięto poprawkę w "+file)
                            assert target.read_bytes()==(FIXED if save else ORIGINAL)
                            print("PASS disk byte comparison", row["apply"])
                        print("PASS Chromium", name, i, row["expect"], flush=True)
                    finally:
                        page.screenshot(path=str(OUT / f"{name}-{i}.png"))
                page.locator("#tools-toggle").click()
                page.locator("#close").click()
                expect(page.locator("body")).to_contain_text("Agent zakończony")
                browser.close()
            child.communicate(timeout=20)
            assert child.returncode == 0
        finally:
            if child.poll() is None:
                child.terminate()
                child.wait(timeout=10)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for suite in sys.argv[1:]:
        test_suite(suite)
