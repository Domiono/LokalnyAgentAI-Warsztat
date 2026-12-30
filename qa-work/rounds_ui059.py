"""Offline Windows/Chromium integration. Disposable workspaces and synthetic pages only.

Run from the checkout with Playwright available. Test the actual HTTP body
parser and UI, substituting only the public search provider and transport.
No live-read success is reported by this script.
"""
from http.client import HTTPResponse
from io import BytesIO
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1] / "bob-python"
ORIGIN = "https://example.org/read-"
TITLE = "Program wymaga 99 GB wolnej pamięci RAM według samego nagłówka."
FIRST = (3, 1, 2)
SECOND = (4, 5, 6)
THIRD = (7, 8, 9)
ALL = FIRST + SECOND + THIRD
PAIR = "Czy zrodla S3 i S1 sie zgadzaja?"
MISSING = "W ostatnim kroku nie było nowego odczytu."
REPORT = "Zapisz liste zrodel"
RESUME = "Wroc do ostatniego researchu"


def sentence(number):
    return f"Program wymaga {number} GB wolnej pamięci RAM podczas pracy."


def fixture(number, failure, chunked):
    encoding = ("utf-8", "cp1250", "iso-8859-2")[number % 3]
    extra = ""
    if number == 6:
        # Force the thousands separator to straddle the old 340-character wrap.
        extra = ("<p>" + ("Opis liniowy " * 25)
                 + "Limit wynosi 1 024 PLN w tym raporcie z poprzedniego pomiaru.</p>")
    html = f"<title>{TITLE}</title><p>{sentence(number)}</p>" + extra
    body = html.encode(encoding)
    length = len(body)
    if chunked:
        # Split in the middle of a UTF-8 character, or at the same letter in a single-byte encoding.
        cut = body.rindex("ę".encode(encoding)) + 1
        parts = (body[:cut], body[cut:])
        data = b"".join(f"{len(part):X};n={i}\r\n".encode("ascii") + part + b"\r\n"
                        for i, part in enumerate(parts))
        end = b"0\r\nX-Trace: finished\r\n\r\n"
        if failure:
            data = {4: data, 5: data + end[:-2], 6: data[:-2] + b"xx" + end}[number]
        else:
            data += end
        head = (f"HTTP/1.1 200 OK\r\nContent-Type: text/html; charset={encoding}\r\n"
                "Transfer-Encoding: chunked\r\n\r\n").encode("ascii")
        return head + data
    if failure:
        if number == 4:
            encoding = "utf-8"  # CP1250 bytes with an incorrect declaration.
        elif number == 5:
            length += 29  # premature EOF
        elif number == 6:
            raise TimeoutError("synthetic transfer")
    head = (f"HTTP/1.1 200 OK\r\nContent-Type: text/html; charset={encoding}\r\n"
            f"Content-Length: {length}\r\n\r\n").encode("ascii")
    return head + body


def serve(work, mode):
    """Apply fixtures in this child only, before opening the local test chat."""
    if os.environ.get("BOB_ROUNDS_QA") != "1" or not (work / "qa-only").is_file():
        raise RuntimeError("The test launcher creates the disposable workspace")
    sys.path.insert(0, str(ROOT))
    import gui
    import public_web
    import web_search

    sequence = "outage" if mode == "partial" else mode
    plan = {
        "complete": ((1, 2, 3, 4, 5), (1, 3, 4, 5, 6), (2, 6, 7, 8, 9)),
        "outage": ((1, 2, 3, 4, 5), (1, 4, 5, 6), (3, 4, 5, 6)),
        "restore": (),
    }[sequence]
    expected = {"complete": ALL, "outage": FIRST + SECOND + SECOND, "restore": ()}[sequence]
    reads, searches, mistakes = [], [], []

    def require(ok):
        if not ok:
            mistakes.append(True)
            raise AssertionError("Unexpected search or network target")

    def search(query):
        require(query.lower() == "program ram" and len(searches) < len(plan))
        items = plan[len(searches)]
        searches.append(True)
        return {"query": query, "provider": "fixture",
                "links": [{"url": ORIGIN + str(n), "label": "Pozycja " + str(n),
                           "snippet": TITLE} for n in items]}

    class MemorySocket(BytesIO):
        def makefile(self, _mode):
            return self

    class Transport:
        def __init__(self, host, ip, timeout):
            require(host == "example.org" and ip == "192.0.2.1" and timeout > 0)

        def request(self, method, path, headers):
            require(len(reads) < len(expected))
            number = expected[len(reads)]
            require(method == "GET" and path == "/read-" + str(number))
            reads.append(number)
            self.data = fixture(number, sequence == "outage" and len(searches) == 2, mode == "partial")

        def getresponse(self):
            frame = HTTPResponse(MemorySocket(self.data))
            frame.begin()
            return frame

        def close(self):
            pass

    public_web.pinned_ip = lambda _: "192.0.2.1"
    public_web.PinnedHTTPS = Transport
    web_search.search = search
    gui.public_status = lambda: True
    sys.argv = ["gui.py", "--project", str(work), "--port", "18451", "--memory",
                str(work / "chat.sqlite"), "--no-browser", "--photo-only"]
    gui.main()
    require(not mistakes and len(searches) == len(plan) and tuple(reads) == expected)


def steps(mode):
    if mode == "restore":
        return [(RESUME, "Wróciłem do ostatniego zachowanego researchu", ALL),
                ("Porownaj wiarygodnosc S9 i S1", "[S9] 9 GB, [S1] 3 GB", ALL)]
    start = [
        ("Wyszukaj w internecie program RAM", ORIGIN + "1", ()),
        ("Przeczytaj wyniki 3, 1 i 2", "[S1] „" + sentence(3) + "”", FIRST),
        (PAIR, "[S3] 2 GB, [S1] 3 GB", FIRST),
    ]
    again = [
        ("Szukaj dalej", "[S1] „" + sentence(4) + "”", SECOND),
        (PAIR, "[S3] 6 GB, [S1] 4 GB", SECOND),
        ("Sprawdz cytat S3: 024 PLN w tym raporcie", "Nie znalazłem tego cytatu", SECOND),
        ("Sprawdz cytat S3: 1 024 PLN w tym raporcie", "Znalazłem ten cytat", SECOND),
    ]
    pending = [
        ("Czy zrodla S1 i S2 sie zgadzaja?", MISSING, ()),
        ("Sprawdz cytat S1: Program wymaga 3 GB", MISSING, ()),
    ]
    if mode in ("outage", "partial"):
        return start + [("Szukaj dalej", "Nie potwierdzam odpowiedzi.", ())] + pending + again + [
            ("Podsumuj wszystkie znalezione zrodla", "Zapisane odczyty z tego researchu: 6", FIRST + SECOND),
            ("Porownaj wiarygodnosc S6 i S1", "[S6] 6 GB, [S1] 3 GB", FIRST + SECOND),
        ]
    return start + again + [
        ("Poszukaj kolejnych zrodel", "[S1] „" + sentence(7) + "”", THIRD),
        (PAIR, "[S3] 9 GB, [S1] 7 GB", THIRD),
        ("Szukaj dalej", "trzy ograniczone rundy", ()),
    ] + pending + [
        ("Podsumuj wszystkie znalezione zrodla", "Zapisane odczyty z tego researchu: 9", ALL),
        ("Porownaj wiarygodnosc S9 i S1", "[S9] 9 GB, [S1] 3 GB", ALL),
        ("Sprawdz cytat S2: Program wymaga 3 GB", "Ten sam tekst znalazłem w [S1]", ALL),
        (RESUME, "Wróciłem do ostatniego zachowanego researchu", ALL),
        ("Sprawdz cytat S9: Program wymaga 9 GB", "Znalazłem ten cytat w zapisanym fragmencie [S9]", ALL),
        (REPORT, "Przygotowałem lokalny raport odczytanych źródeł.", ALL),
    ]


def source_controls(bubble, order):
    buttons = bubble.locator("button").evaluate_all("nodes=>nodes.map(n=>[n.textContent,n.title])")
    links = bubble.locator("a[href^='https://']").evaluate_all("nodes=>nodes.map(n=>[n.textContent,n.href])")
    for items, template in ((buttons, "Otwórz źródło {} · example.org"), (links, "Zobacz stronę S{} (nowa karta)")):
        expected = [[template.format(i), ORIGIN + str(source)] for i, source in enumerate(order, 1)]
        if items != expected:
            raise AssertionError("Wrong number, position or target of the source controls")


def export(page, bubble):
    with page.expect_download() as event:
        bubble.locator("a[download='Bob-zrodla.txt']").click()
    data = event.value.path().read_text(encoding="utf-8")
    rows = [line for line in data.splitlines() if line.startswith("[S")]
    if rows != [f"[S{i}] {ORIGIN}{source}" for i, source in enumerate(ALL, 1)]:
        raise AssertionError("Wrong exported source addresses")
    if "Program wymaga" in data or data.count("UTC") != len(ALL):
        raise AssertionError("Expected timestamps and no page body in manifest")


def session(browser, work, mode):
    from playwright.sync_api import expect
    env = dict(os.environ, HOME=str(work), USERPROFILE=str(work), PYTHONUTF8="1",
               PYTHONDONTWRITEBYTECODE="1", BOB_ROUNDS_QA="1")
    proc = subprocess.Popen(
        [sys.executable, str(Path(__file__).resolve()), "--fixture", str(work), mode],
        env=env, cwd=ROOT, stdout=subprocess.PIPE, text=True, encoding="utf-8")
    page = browser.new_page(viewport={"width": 480, "height": 920})
    errors = []
    page.on("pageerror", lambda _: errors.append(True))
    page.on("dialog", lambda dialog: dialog.accept())
    try:
        url = proc.stdout.readline().strip().partition("adres: ")[2]
        if not url.startswith("http://127.0.0.1:"):
            raise RuntimeError("Disposable chat did not start")
        page.goto(url)
        chat = page.locator("#chat-history .bubble")
        prior = len(steps("complete")) if mode == "restore" else 0
        if prior:
            expect(chat).to_have_count(prior*2, timeout=30000)
            source_controls(chat.last, ALL)
        for i, (prompt, expected, order) in enumerate(steps(mode), 1):
            page.locator("#chat-input").fill(prompt)
            page.locator("#chat-send").click()
            expect(chat).to_have_count(2*(prior+i), timeout=30000)
            expect(chat.last).to_contain_text(expected)
            expect(page.locator("#chat-send")).to_be_enabled()
            if mode == "restore" or i > 1:
                expect(chat.last).not_to_contain_text("99 GB")
                source_controls(chat.last, order)
            if mode in ("outage", "partial") and i == 4:
                reason = "niepełna odpowiedź serwera" if mode == "partial" else "niepotwierdzone kodowanie tekstu"
                expect(chat.last).to_contain_text(reason)
                expect(chat.last).to_contain_text("błąd odczytu 3")
                expect(chat.last).not_to_contain_text("GB")
                # The last failure is a useful progress message. No previous
                # page, URL, title or text may remain alongside that status.
                status = reason if mode == "partial" else "przekroczony czas odczytu"
                expect(page.locator("#work-preview")).to_be_visible()
                expect(page.locator("#work-preview-status")).to_contain_text(status)
                expect(page.locator("#work-preview-count")).to_have_text("Nie odczytano jeszcze strony.")
                for field in ("address", "title", "body"):
                    expect(page.locator("#work-preview-" + field)).to_have_text("")
            if expected == MISSING:
                expect(chat.last).not_to_contain_text("https:")
                expect(chat.last).not_to_contain_text("GB")
                expect(page.locator("#work-preview")).to_be_hidden()
            if prompt == REPORT:
                export(page, chat.last)
        page.locator("#tools-toggle").click()
        page.locator("#close").click()
        expect(page.locator("body")).to_contain_text("Agent zakończony")
        if proc.wait(timeout=20) or errors:
            raise RuntimeError("Browser or transport check failed")
        print("PASS Chromium offline rounds", mode, len(steps(mode)), "turns", flush=True)
    finally:
        page.close()
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=10)


def run():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=(os.environ.get("BOB_QA_BROWSER") or shutil.which("chromium")
                             or shutil.which("google-chrome")), headless=True)
        try:
            for modes in (("complete", "restore"), ("outage",), ("partial",)):
                with tempfile.TemporaryDirectory() as td:
                    work = Path(td)
                    (work / "qa-only").touch()
                    for mode in modes:
                        session(browser, work, mode)
        finally:
            browser.close()


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--fixture":
        serve(Path(sys.argv[2]), sys.argv[3])
    else:
        run()
