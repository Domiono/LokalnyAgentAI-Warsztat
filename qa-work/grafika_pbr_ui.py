"""Opt-in narrow desktop chat test for local PBR viewing controls. No Blender required."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from urllib.parse import unquote
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1] / "bob-python"


def main():
    with tempfile.TemporaryDirectory(prefix="bob-ui-surface-") as directory:
        root = Path(directory)
        project = root / "project"
        project.mkdir()
        db = root / "history.sqlite"
        env = dict(os.environ, HOME=directory, USERPROFILE=directory, PYTHONUTF8="1")
        cmd = [sys.executable, "-c", "import gui;gui.WindowsCredential.load=lambda self:None;gui.public_status=lambda:True;gui.main()",
               "--project", str(project), "--port", "18086", "--memory", str(db),
               "--no-browser", "--photo-only"]
        with subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True, encoding="utf-8") as proc:
            try:
                url = proc.stdout.readline().strip().split("adres: ", 1)[1]
                with sync_playwright() as pw:
                    browser = pw.chromium.launch(executable_path=os.environ.get("BOB_QA_BROWSER"), headless=True)
                    page = browser.new_page(viewport={"width": 390, "height": 780})
                    errors = []
                    page.on("pageerror", lambda e: errors.append(type(e).__name__))
                    page.goto(url)
                    expect.set_options(timeout=60000)
                    field, send = page.locator("#chat-input"), page.locator("#chat-send")
                    last = page.locator("#chat-history .bubble").last

                    def ask(text, expected):
                        field.fill(text)
                        send.click()
                        expect(last).to_contain_text(expected)
                        expect(send).to_be_enabled()

                    sphere = last.get_by_role("button", name="Pokaż na kuli")
                    sketch = last.get_by_role("button", name="Pokaż na szkicu 3D")
                    back = last.get_by_role("button", name="Wróć do szkicu")
                    export = last.get_by_text("Zapisz receptę 3D (JSON)", exact=True)
                    ask("Stwórz teksturę cegły 256", "Wygenerowałem cztery mapy materiału")
                    expect(sketch).to_have_count(0)
                    sphere.click()
                    expect(last).to_contain_text("Podgląd materiału na kuli")
                    expect(last.locator("img")).to_be_visible()
                    expect(send).to_be_enabled()
                    ask("Wymodeluj lokalnie szafkę 80x40x85 cm", "80 × 40 × 85 cm")
                    before = json.loads(unquote(export.get_attribute("href").split(",", 1)[1]))
                    ask("Zrób teksturę PBR metalu 256", "Wygenerowałem cztery mapy materiału PBR „metal”")
                    page.goto("about:blank")
                    page.goto(url)
                    expect(sphere).to_be_visible()
                    expect(sketch).to_be_visible()
                    field.fill("Jeszcze piszę")
                    sketch.click()
                    expect(field).to_have_value("Jeszcze piszę")
                    field.fill("")
                    sketch.click()
                    expect(last).to_contain_text("Na szkicu z ukosa widzisz materiał PBR „metal”")
                    expect(last.locator("img")).to_be_visible()
                    expect(export).to_have_count(0)
                    expect(last.get_by_role("button", name="Wyrenderuj lokalnie")).to_have_count(0)
                    expect(back).to_be_visible()
                    page.goto("about:blank")
                    page.goto(url)
                    back.click()
                    expect(last).to_contain_text("Szkic 3D z ukosa.")
                    expect(last.locator("img")).to_be_visible()
                    expect(send).to_be_enabled()
                    after = json.loads(unquote(export.get_attribute("href").split(",", 1)[1]))
                    assert before == after
                    assert len(list(root.glob("LocalAgent/creative-jobs/*/recipe.json"))) == 1
                    assert not list(root.glob("LocalAgent/creative-jobs/*/output"))
                    assert len(list(root.glob("LocalAgent/material-jobs/*/output"))) == 2
                    with closing(sqlite3.connect(db)) as con:
                        assert con.execute("SELECT COUNT(*) FROM chat_media WHERE archive IS NOT NULL").fetchone()[0] == 2
                    assert not errors and not list(project.iterdir())
                    page.once("dialog", lambda dialog: dialog.accept())
                    page.locator("#tools-toggle").click()
                    page.locator("#close").click()
                    expect(page.locator("body")).to_contain_text("Agent zakończony")
                    browser.close()
                proc.communicate(timeout=20)
                assert proc.returncode == 0
                print("PASS: PBR controls, typed text, sphere, mapped sketch, reload, unchanged recipe, no new job")
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    proc.wait(timeout=10)


if __name__ == "__main__":
    main()
