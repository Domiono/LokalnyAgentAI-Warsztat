"""Opt-in local desktop transfer of a synthetic photo draft. No generation, no network APIs."""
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


def main():
    root = Path(__file__).resolve().parents[1] / "bob-python"
    with tempfile.TemporaryDirectory(prefix="bob-ui-photo-") as directory:
        project = Path(directory) / "project"
        project.mkdir()
        db = Path(directory) / "history.sqlite"
        env = dict(os.environ, HOME=directory, USERPROFILE=directory, PYTHONUTF8="1")
        cmd = [sys.executable, "-c", "import gui;gui.WindowsCredential.load=lambda self:None;gui.public_status=lambda:True;gui.main()",
               "--project", str(project), "--port", "18086", "--memory", str(db),
               "--no-browser", "--photo-only"]
        proc = subprocess.Popen(cmd, cwd=root, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, encoding="utf-8")
        try:
            url = proc.stdout.readline().strip().split("adres: ", 1)[1]
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=os.environ.get("BOB_QA_BROWSER"), headless=True)
                page = browser.new_page(viewport={"width": 480, "height": 900})
                errors = []
                page.on("pageerror", lambda e: errors.append(type(e).__name__))
                page.goto(url)
                expect.set_options(timeout=30000)
                send = page.locator("#chat-send")
                last = page.locator("#chat-history .bubble").last

                def ask(text, expected):
                    page.locator("#chat-input").fill(text)
                    send.click()
                    expect(last).to_contain_text(expected)
                    expect(send).to_be_enabled()

                def read_draft():
                    link = last.get_by_text("Zapisz opis obrazu (JSON)", exact=True)
                    expect(link).to_be_visible()
                    expect(link).to_have_attribute("download", "photo.json")
                    data = link.get_attribute("href")
                    assert data.startswith("data:application/json;")
                    return json.loads(unquote(data.split(",", 1)[1]))

                ask("Zrób zdjęcie wizytówki test@example.invalid", "Opis może zawierać dane prywatne")
                ask("Zrób zdjęcie " + "x"*1001, "Nie skracam go automatycznie")
                ask("Zrób lokalnie zdjęcie rynku, ziarno 17", "Ziarno 17.")
                page.goto("about:blank")
                page.goto(url)
                recipe = read_draft()
                assert recipe == {"prompt": "Zrób zdjęcie rynku", "steps": 4,
                                  "seed": 17, "width": 512, "height": 512}
                transfer = project / "photo.json"
                transfer.write_text(json.dumps(recipe), encoding="utf-8")
                ask("Wczytaj opis obrazu z pliku photo.json", "Wczytałem lokalny opis obrazu")
                transfer.unlink()
                page.goto("about:blank")
                page.goto(url)
                assert read_draft() == recipe
                assert not list(Path(directory).glob("LocalAgent/photo-jobs/*"))
                form = last.get_by_role("button", name="Wypełnij formularz SD-Turbo")
                form.click()
                task = page.locator("#photo-task")
                expect(task).to_be_visible()
                expect(task).to_have_value(recipe["prompt"])
                expect(page.locator("#photo-seed")).to_have_value("17")
                expect(page.locator("#photo-steps")).to_have_value("4")
                task.fill("Inny opis")
                page.locator("#tools-toggle").click()
                page.once("dialog", lambda dialog: dialog.dismiss())
                form.click()
                expect(task).to_have_value("Inny opis")
                page.once("dialog", lambda dialog: dialog.accept())
                form.click()
                expect(task).to_have_value(recipe["prompt"])
                page.locator("#photo-plan").click()
                expect(page.locator("#photo-result")).to_contain_text("job_id")
                files = list(Path(directory).glob("LocalAgent/photo-jobs/*/photo.json"))
                assert len(files) == 1 and json.loads(files[0].read_bytes()) == recipe
                render = page.locator("#photo-render")
                expect(render).to_be_enabled()
                changed = dict(recipe, seed=18)
                files[0].write_text(json.dumps(changed), encoding="utf-8")
                # Even in a regression, this test cannot start a real engine.
                page.locator("#photo-engine").fill(str(project / "missing" / "sd-cli.exe"))
                page.once("dialog", lambda dialog: dialog.accept())
                render.click()
                expect(page.locator("#photo-result")).to_contain_text("Opis obrazu zmienił się")
                page.locator("#photo-seed").fill("19")
                expect(render).to_be_disabled()
                page.locator("#photo-seed").fill("")
                page.locator("#photo-plan").click()
                expect(page.locator("#photo-result")).to_contain_text("Podaj ziarno")
                expect(render).to_be_disabled()
                assert not list(Path(directory).glob("LocalAgent/photo-jobs/*/image.png"))
                with closing(sqlite3.connect(db)) as stored:
                    assert not stored.execute(
                        "SELECT id FROM chat_messages WHERE content LIKE '%example.invalid%'").fetchall()
                    assert not stored.execute("SELECT message_id FROM chat_media").fetchall()
                assert not errors
                browser.close()
            print("PASS: private data rejection, long input, reload, photo.json transfer, form consent, exact seed, stale form refusal, no render")
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=10)


if __name__ == "__main__":
    main()
