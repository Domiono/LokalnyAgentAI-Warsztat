"""Opt-in local browser and Blender E2E; no GitHub credentials or external model."""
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
    engine = os.environ["BOB_QA_BLENDER"]
    assert Path(engine).is_file()
    with tempfile.TemporaryDirectory(prefix="bob-ui-graphics-") as directory:
        root = Path(directory)
        project = root / "project"
        project.mkdir()
        db = root / "history.sqlite"
        env = dict(os.environ, HOME=directory, USERPROFILE=directory, PYTHONUTF8="1")
        cmd = [sys.executable, "-c", "import gui;gui.WindowsCredential.load=lambda self:None;gui.public_status=lambda:True;gui.main()",
               "--project", str(project), "--port", "18085", "--memory", str(db),
               "--no-browser", "--photo-only"]
        proc = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, encoding="utf-8")
        try:
            url = proc.stdout.readline().strip().split("adres: ", 1)[1]
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=os.environ.get("BOB_QA_BROWSER"), headless=True)
                page = browser.new_page(viewport={"width": 480, "height": 900})
                errors = []
                page.on("pageerror", lambda e: errors.append(type(e).__name__))
                page.goto("about:blank")
                page.goto(url)
                expect.set_options(timeout=30000)
                send = page.locator("#chat-send")
                last = page.locator("#chat-history .bubble").last

                def ask(text, expected):
                    page.locator("#chat-input").fill(text)
                    send.click()
                    expect(last).to_contain_text(expected)
                    expect(send).to_be_enabled()

                ask("Wymodeluj lokalnie drewnianą ławkę 130×55×83 cm", "130 × 55 × 83 cm")
                page.goto("about:blank")
                page.goto(url)
                link = last.get_by_text("Zapisz receptę 3D (JSON)", exact=True)
                expect(link).to_be_visible()
                data = link.get_attribute("href")
                assert data.startswith("data:application/json;")
                recipe = json.loads(unquote(data.split(",", 1)[1]))
                assert recipe["name"] == "bench"
                transfer = project / "recipe.json"
                transfer.write_text(unquote(data.split(",", 1)[1]), encoding="utf-8")
                ask("Wczytaj receptę 3D z pliku recipe.json", "Wczytałem lokalną receptę 3D")
                assert not list(root.glob("LocalAgent/creative-jobs/*/output"))
                assert json.loads(transfer.read_bytes()) == recipe
                data = link.get_attribute("href")
                assert json.loads(unquote(data.split(",", 1)[1])) == recipe
                transfer.unlink()  # The approved local snapshot must now be self-contained.
                sketch = last.get_by_role("button", name="Pokaż szkic 3D")
                field = page.locator("#chat-input")
                field.fill("Jeszcze piszę")
                sketch.click()
                expect(field).to_have_value("Jeszcze piszę")
                field.fill("")
                last.get_by_label("Kierunek szkicu 3D").select_option(label="z tyłu")
                sketch.click()
                expect(last).to_contain_text("Szkic 3D z tyłu.")
                expect(last.locator("img")).to_be_visible()
                expect(send).to_be_enabled()
                assert not list(root.glob("LocalAgent/creative-jobs/*/output"))
                assert json.loads(unquote(link.get_attribute("href").split(",", 1)[1])) == recipe
                page.goto("about:blank")
                page.goto(url)
                expect(last.locator("img")).to_be_visible()
                ask("Ustaw szerokość ostatniego szkicu 3D na 137 cm", "137 × 55 × 83 cm")
                resized = json.loads(unquote(link.get_attribute("href").split(",", 1)[1]))
                assert resized["parts"] != recipe["parts"] and resized["materials"] == recipe["materials"]
                ask("Zmień szerokość szkicu 3D na 130 cm", "130 × 55 × 83 cm")
                assert json.loads(unquote(link.get_attribute("href").split(",", 1)[1])) == recipe
                ask("Zmień kolor szkicu 3D na #7E4B26", "kolor bazowy #7E4B26")
                selected = json.loads(unquote(link.get_attribute("href").split(",", 1)[1]))
                assert selected["parts"] == recipe["parts"] and selected["materials"] != recipe["materials"]
                page.goto("about:blank")
                page.goto(url)
                expect(last.locator("img")).to_be_visible()
                assert json.loads(unquote(link.get_attribute("href").split(",", 1)[1])) == selected
                drafts = [json.loads(p.read_bytes()) for p in root.glob("LocalAgent/creative-jobs/*/recipe.json")]
                assert recipe in drafts and resized in drafts and selected in drafts
                assert not list(root.glob("LocalAgent/creative-jobs/*/output"))
                button = last.get_by_role("button", name="Wyrenderuj lokalnie")
                button.click()
                expect(last).to_contain_text("Podaj ścieżkę")
                last.get_by_label("Ścieżka do zaufanego Blendera").fill(engine)
                page.once("dialog", lambda dialog: dialog.dismiss())
                button.click()
                assert not list(root.glob("LocalAgent/creative-jobs/*/output"))
                # Preserve the last confirmed draft. Later restore this private test DB
                # to reproduce an interruption after the files reached disk.
                snapshot = root / "before-render.sqlite"
                with closing(sqlite3.connect(db)) as live, closing(sqlite3.connect(snapshot)) as saved:
                    live.backup(saved)
                page.once("dialog", lambda dialog: dialog.accept())
                button.click()
                expect(last).to_contain_text("Blender utworzył model lokalnie", timeout=250000)
                expect(send).to_be_enabled()
                expect(last.locator("img")).to_be_visible()
                expect(last.get_by_text("Zapisz pliki (ZIP)", exact=True)).to_be_visible()
                ask("Pokaż ostatni model 3D", "Nie zlecam ponownie")
                expect(last.locator("img")).to_be_visible()
                page.goto("about:blank")
                page.goto(url)
                expect(last.locator("img")).to_be_visible()
                assert not errors
                reports = list(root.glob("LocalAgent/creative-jobs/*/output/report.json"))
                assert len(reports) == 1
                assert json.loads((reports[0].parents[1] / "recipe.json").read_bytes()) == selected
                assert json.loads(reports[0].read_text(encoding="utf-8"))["dimensions_m"] == [1.3, .55, .83]
                assert not list(project.iterdir())
                with closing(sqlite3.connect(db)) as con:
                    assert con.execute("SELECT COUNT(*) FROM chat_media WHERE archive IS NOT NULL").fetchone()[0] == 1
                    assert con.execute("SELECT COUNT(*) FROM chat_media_refs").fetchone()[0] == 1
                stamp = reports[0].stat().st_mtime_ns
                with closing(sqlite3.connect(db)) as live, closing(sqlite3.connect(snapshot)) as saved:
                    saved.backup(live)
                page.goto("about:blank")
                page.goto(url)
                recover = last.get_by_role("button", name="Odzyskaj zapisany model")
                expect(recover).to_be_visible()
                expect(last.get_by_label("Ścieżka do zaufanego Blendera")).to_have_count(0)
                page.once("dialog", lambda dialog: dialog.accept())
                recover.click()
                expect(last).to_contain_text("Odzyskałem sprawdzony model")
                expect(last.locator("img")).to_be_visible()
                assert reports[0].stat().st_mtime_ns == stamp
                assert len(list(root.glob("LocalAgent/creative-jobs/*/output/report.json"))) == 1
                assert not errors and not list(project.iterdir())
                # A finished draft can be edited. Restoring it should enable an explicit
                # new render without duplicating the completed ZIP or offering recovery.
                ask("Zmień szerokość szkicu 3D na 145 cm", "145 × 55 × 83 cm")
                wider = json.loads(unquote(link.get_attribute("href").split(",", 1)[1]))
                assert wider["parts"] != selected["parts"] and wider["materials"] == selected["materials"]
                ask("Porównaj szkic 3D z poprzednią wersją", "Szerokość zmieniła się z 130 cm na 145 cm")
                ask("Cofnij ostatnią zmianę szkicu 3D", "Cofnąłem zmianę szkicu 3D")
                expect(recover).to_have_count(0)
                expect(button).to_be_visible()
                assert json.loads(unquote(link.get_attribute("href").split(",", 1)[1])) == selected
                page.goto("about:blank")
                page.goto(url)
                expect(button).to_be_visible()
                ask("Ponów zmianę szkicu 3D", "Ponowiłem zmianę szkicu 3D")
                assert json.loads(unquote(link.get_attribute("href").split(",", 1)[1])) == wider
                ask("Przywróć poprzednią wersję szkicu 3D", "Cofnąłem zmianę szkicu 3D")
                assert json.loads(unquote(link.get_attribute("href").split(",", 1)[1])) == selected
                expect(recover).to_have_count(0)
                expect(button).to_be_visible()
                assert len(list(root.glob("LocalAgent/creative-jobs/*/recipe.json"))) == len(drafts) + 2
                assert len(list(root.glob("LocalAgent/creative-jobs/*/output/report.json"))) == 1
                assert reports[0].stat().st_mtime_ns == stamp
                with closing(sqlite3.connect(db)) as con:
                    assert con.execute("SELECT COUNT(*) FROM chat_media WHERE archive IS NOT NULL").fetchone()[0] == 1
                assert not errors and not list(project.iterdir())
                page.once("dialog", lambda dialog: dialog.accept())
                page.locator("#tools-toggle").click()
                page.locator("#close").click()
                expect(page.locator("body")).to_contain_text("Agent zakończony")
                browser.close()
            proc.communicate(timeout=20)
            assert proc.returncode == 0
            print("PASS: Blender local chat, reload, JSON export/import, sketch revisions, cancel, render, archive, reopen, disk recovery, undo/redo, unchanged project")
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=10)


if __name__ == "__main__":
    main()
