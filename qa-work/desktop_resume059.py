"""Restart the real desktop chat against disposable projects and one synthetic DB."""
from contextlib import contextmanager, closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

from playwright.sync_api import expect, sync_playwright
from kontekst_fixtures import create

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "result"


@contextmanager
def session(browser, folder, project, number):
    home = str(folder)
    env = {**os.environ, "HOME": home, "USERPROFILE": home, "PYTHONUTF8": "1"}
    child = subprocess.Popen(
        [sys.executable, "-c", "import gui;gui.public_status=lambda:True;gui.main()",
         "--project", str(project), "--port", "18176", "--memory", str(folder / "memory.sqlite"),
         "--no-browser", "--photo-only"],
        cwd=ROOT / "bob-python", env=env, stdout=subprocess.PIPE, text=True, encoding="utf-8")
    context = browser.new_context(viewport={"width": 460, "height": 860})
    page = context.new_page()
    page.on("dialog", lambda dialog: dialog.accept())
    try:
        # The local URL contains a session token. Never print it in the test log.
        url = child.stdout.readline().strip().split("adres: ", 1)[1]
        try:
            page.goto(url)
        except Exception:
            raise RuntimeError("The test GUI did not open") from None
        page.locator("#chat-history > *").first.wait_for()
        yield page
        page.screenshot(path=str(OUT / f"desktop-resume-{number}.png"))
        page.locator("#tools-toggle").click()
        page.locator("#close").click()
        expect(page.locator("body")).to_contain_text("Agent zakończony")
        child.communicate(timeout=20)
        assert child.returncode == 0
        print("PASS closed desktop process", number, flush=True)
    finally:
        context.close()
        if child.poll() is None:
            child.terminate()
            child.wait(timeout=10)


def send(page, text, expected, *, forbidden=None, exact=False):
    page.locator("#chat-input").fill(text)
    page.locator("#chat-send").click()
    expect(page.locator("#chat-input")).to_have_value("", timeout=30000)
    expect(page.locator("#chat-send")).to_be_enabled()
    messages = page.locator("#chat-history .bubble")
    expect(messages.nth(-2)).to_have_text(text)
    reply = page.locator("#chat-history .bubble.assistant").last
    if exact:
        expect(reply).to_have_text(expected)
    else:
        expect(reply).to_contain_text(expected)
    if forbidden:
        expect(reply).not_to_contain_text(forbidden)
    print("PASS latest desktop reply", expected, flush=True)


def check_disk(folder, expected_notes, messages=None):
    with closing(sqlite3.connect(folder / "memory.sqlite")) as db:
        raw = db.execute("SELECT value FROM chat_options WHERE name='personal_memory'").fetchone()
        assert raw is not None and json.loads(raw[0]) == expected_notes
        if messages is not None:
            assert db.execute("SELECT count(*) FROM chat_messages").fetchone()[0] == messages
        orphan = db.execute("SELECT count(*) FROM chat_anchors WHERE message_id NOT IN "
                            "(SELECT id FROM chat_messages)").fetchone()[0]
        assert orphan == 0
    print("PASS desktop DB after shutdown", flush=True)


def run(browser, folder):
    a = folder / "first"
    b = folder / "second"
    a.mkdir()
    b.mkdir()
    create(a)
    other = b / "mathdemo.py"
    other.write_text("# inny projekt\n# test\n# DRUGI_SENTINEL\n# inny wiersz\n", encoding="utf-8")
    note = "mam na imię Łukasz."
    with session(browser, folder, a, 1) as page:
        send(page, "Zapamiętaj, że " + note, "Zapamiętałem: " + note)
        send(page, "Przelicz 180 litrów na godzinę na litry na minutę. Podaj tylko liczbę.", "3", exact=True)
        for i in range(4, 28):
            send(page, f"A {i * 60}?", str(i), exact=True)
        messages = page.locator("#chat-history .bubble")
        expect(messages).to_have_count(40)
        expect(messages.first).to_have_text("A 480?")
        expect(page.locator("#chat-history")).not_to_contain_text("Łukasz")
    check_disk(folder, [note], 40)
    with session(browser, folder, a, 2) as page:
        expect(page.locator("#chat-history .bubble")).to_have_count(40)
        send(page, "A 1740?", "29", exact=True)
        send(page, "Bob, zacznijmy od nowa.", "Zaczynamy od nowa.")
        send(page, "Jak mam na imei?", "Masz na imię Łukasz.")
        send(page, "Zamiast mam na imię Łukasz, zapamiętaj, że mam na imię Ewa.", "Poprawiłem pamięć")
    check_disk(folder, ["mam na imię Ewa."], 40)
    with session(browser, folder, a, 3) as page:
        send(page, "Jak się nazywam?", "Masz na imię Ewa.", forbidden="Łukasz")
        send(page, "Pokaż wiersze 1–2 w pliku mathdemo.py", "return a + b")
    with session(browser, folder, a, 4) as page:
        send(page, "Pokaż kolejne wiersze", "Odczyt wierszy 3–4")
    with session(browser, folder, b, 5) as page:
        send(page, "Pokaż kolejne wiersze", "Najpierw odczytaj plik w bieżącym projekcie",
             forbidden="DRUGI_SENTINEL")
        send(page, "Pokaż wiersze 1–2 w pliku mathdemo.py", "inny projekt")
    original_b = other.read_bytes()
    other.write_bytes(original_b + b"# zmiana\n")
    with session(browser, folder, b, 6) as page:
        send(page, "Pokaż kolejne wiersze", "Plik zmienił się od ostatniego odczytu",
             forbidden="DRUGI_SENTINEL")
        page.locator("#tools-toggle").click()
        page.locator("#chat-clear").click()
        expect(page.locator("#chat-history .bubble")).to_have_count(0)
        page.locator("#tools-toggle").click()
    check_disk(folder, ["mam na imię Ewa."], 0)
    with session(browser, folder, a, 7) as page:
        expect(page.locator("#chat-history .bubble")).to_have_count(0)
        send(page, "Jak sie nazywam?", "Masz na imię Ewa.")
        send(page, "Zapomnij, że mam na imię Ewa.", "Usunąłem tę informację z pamięci.")
    check_disk(folder, [], 4)
    with session(browser, folder, a, 8) as page:
        send(page, "Jak mam na imię?", "Nie mam zapisanego imienia.", forbidden="Ewa")
        send(page, "Stwórz teksturę cegły 256", "256×256")
        send(page, "Pokaż sprawdzone rozwiązania dla PBR", "Źródło wyniku — lokalny generator materiałów.")
    with session(browser, folder, a, 9) as page:
        send(page, "Skąd wiesz, że to działa?", "Lokalny generator ukończył tworzenie materiału.")
        send(page, "Odrzuć rozwiązanie 1", "Wyłączyłem to rozwiązanie z lokalnych podpowiedzi.")
    with session(browser, folder, a, 10) as page:
        send(page, "Pokaż sprawdzone rozwiązania dla PBR", "Nie mam pasujących, potwierdzonych rozwiązań")
        send(page, "Pokaż odrzucone rozwiązania", "Aby ponownie korzystać z wniosku")
        send(page, "Pokaż potwierdzenie rozwiązania 1", "Ten wniosek jest wyłączony z podpowiedzi.")
        send(page, "Przywróć rozwiązanie 1", "Przywróciłem to rozwiązanie do lokalnych podpowiedzi.")
    with session(browser, folder, a, 11) as page:
        send(page, "Pokaż sprawdzone rozwiązania dla PBR", "Źródło wyniku — lokalny generator materiałów.")
    # Damage a disposable fixture only after the application has closed. A
    # read, failed update and ordinary restart must preserve its exact bytes.
    damaged = '{"SYNTHETIC_BROKEN":"incomplete"}'
    with closing(sqlite3.connect(folder / "memory.sqlite")) as db, db:
        db.execute("UPDATE chat_options SET value=? WHERE name='personal_memory'", (damaged,))
    with session(browser, folder, a, 12) as page:
        send(page, "Co pamiętasz?", "Niczego nie zmieniłem.", forbidden="SYNTHETIC_BROKEN")
        send(page, "Jaką piję kawę?", "Nie mogę odczytać zapisanych informacji.", forbidden="SYNTHETIC_BROKEN")
        send(page, "Zapamiętaj, że mam na imię Ola.", "Nie mogę odczytać zapisanych informacji.")
    with closing(sqlite3.connect(folder / "memory.sqlite")) as db:
        assert db.execute("SELECT value FROM chat_options WHERE name='personal_memory'").fetchone()[0] == damaged
    with session(browser, folder, a, 13) as page:
        send(page, "Jak mam na imię?", "Nie mogę odczytać zapisanych informacji.")
        send(page, "Usuń zapamiętane informacje", "Usunąłem zapamiętane informacje.")
        send(page, "Jak mam na imię?", "Nie mam zapisanego imienia.", forbidden="Ola")
        send(page, "Zapamiętaj, że piję kawę bez cukru.", "Zapamiętałem")
        send(page, "Zapamiętaj, że mój pies ma na imię Łatek.", "Zapamiętałem")
    check_disk(folder, ["mój pies ma na imię Łatek.", "piję kawę bez cukru."])
    with session(browser, folder, b, 14) as page:
        send(page, "Jaką piję kawę?", "Pijesz kawę bez cukru.", exact=True)
        send(page, "Jak się nazywa mój pies?", "Twój pies ma na imię Łatek.", exact=True)
        send(page, "Zamiast piję kawę bez cukru, zapamiętaj, że piję kawę z mlekiem.", "Poprawiłem pamięć")
        send(page, "Przelicz 180 litrów na godzinę. Podaj tylko liczbę.", "Na jaką jednostkę przeliczyć 180 l/h?")
    with session(browser, folder, b, 15) as page:
        send(page, "Na litry na minutę.", "3", exact=True)
        send(page, "Jaką kawę piję?", "Pijesz kawę z mlekiem.", exact=True, forbidden="cukru")
        send(page, "Zapamiętaj, że nie piję kawy.", "Zapamiętałem")
        send(page, "Jaką piję kawę?", "Mam różne zapisy", forbidden="mlekiem")
        send(page, "Skąd wiesz?", "Nie mogę wskazać jednej aktualnej notatki.", forbidden="cukru")
        send(page, "Jak się nazywa mój pies?", "Twój pies ma na imię Łatek.", exact=True)
    with session(browser, folder, a, 16) as page:
        send(page, "Skąd o tym wiesz?", "Skorzystałem z Twojej notatki „mój pies ma na imię Łatek”.")
    with session(browser, folder, a, 17) as page:
        send(page, "Zamiast tego zapamiętaj, że mój pies ma na imię Bruno.", "Poprawiłem pamięć")
        send(page, "Jak ma na imię mój pies?", "Twój pies ma na imię Bruno.", exact=True, forbidden="Łatek")
        send(page, "Zapomnij, że mój pies ma na imię Bruno.", "Usunąłem tę informację z pamięci.")
    with session(browser, folder, a, 18) as page:
        send(page, "Jak ma na imię mój pies?", "Nie widzę jednoznacznej odpowiedzi", forbidden="Bruno")
        send(page, "Usuń zapamiętane informacje", "Usunąłem zapamiętane informacje.")
    check_disk(folder, [])
    assert other.read_bytes() == original_b + b"# zmiana\n"


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=os.environ.get("BOB_QA_BROWSER"))
        try:
            run(browser, Path(td))
        finally:
            browser.close()
