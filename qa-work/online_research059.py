"""Common UI checks for live, allowlisted public documents.

These checks run outside ordinary QA. A visible local hint, a blocked domain,
an answer without evidence or a skipped phase cannot produce a passing run.
No page text, screenshots, session URLs or credentials go into the report.
"""
from dataclasses import dataclass
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


PYTHON = "https://docs.python.org/3.12/library/exceptions.html"
PYTHON_ALT = "https://docs.python.org/3.12/builtins/exceptions.html"
BLENDER = "https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html"
GODOT = ("https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/"
         "importing_3d_scenes/model_export_considerations.html")
GODOT_FILES = "https://docs.godotengine.org/en/stable/classes/class_gltfstate.html"
GLTF_TERMS = (r"\bgltf\b", r"\btextures?\b")
FILE_TERMS = (r"\bfiles?\b", r"\bpaths?\b")
ASK_PYTHON = "Co oznacza blad KeyError w Pythonie 3.12?"
COMPARE = f"Porownaj strony {BLENDER} i {GODOT} na temat glTF texture"
CANCEL = f"Porownaj strony {GODOT} i {BLENDER} na temat glTF texture"
REFRESH = "Odswiez zrodlo S1"
QUOTE = "Sprawdz cytat S1: Raised when a mapping"
RESUME = "Wroc do ostatniego wyszukiwania"
WARMUP = "Przelicz 200 bar na MPa"
PHRASE = "Raised when a mapping"


@dataclass(frozen=True)
class Evidence:
    text: str
    buttons: tuple = ()
    previews: tuple = ()
    # Desktop exposes the URL in the link title. Android exposes it in the
    # actual preview and in the explicit local recall of the saved sources.
    links: tuple = ()


def button_matches(view, index, url):
    host = urlsplit(url).hostname
    expected = f"Otwórz źródło {index} · {host}"
    if expected not in view.buttons:
        return False
    return not view.links or (index, url) in view.links


def python_url(view):
    for url in (PYTHON, PYTHON_ALT):
        if (f"[S1] {url}" in view.text and "Fragment dokumentacji [S1]" in view.text
                and PHRASE in view.text and "Nie udało mi się potwierdzić" not in view.text
                and button_matches(view, 1, url)):
            return url
    return None


def source_quote(view, number):
    marker = f"[S{number}]"
    match = re.search(r"(?m)^" + re.escape(marker) + r" „([^\n]{30,350})”", view.text)
    return match[1] if match else None


def source_position(view, url, terms=GLTF_TERMS):
    """Match both the exact final address in a real read preview and its quote."""
    for position in (1, 2):
        if not button_matches(view, position, url):
            continue
        marker = f"[S{position}]"
        quote = source_quote(view, position)
        if not quote or not all(re.search(term, quote, re.I) for term in terms):
            continue
        if any(url in p.splitlines() and "źródło " + marker in p and quote in p for p in view.previews):
            return position
    return None


def read_issue(text, host):
    """Recognize only the app's fixed labels before the first article quotation."""
    header = text.split("„", 1)[0]
    match = re.search(r"(?m)^Nie odczytałem " + re.escape(host) + r" \(([^)\n]{2,64})\)\.$", header)
    if not match:
        return None
    if re.fullmatch(r"HTTP [1-5][0-9]{2}", match[1]):
        return "http-" + match[1][-3:]
    return {
        "brak adresu serwera": "dns",
        "przekroczony czas odczytu": "timeout",
        "nie udało się potwierdzić połączenia TLS": "tls",
        "niepełna odpowiedź serwera": "incomplete-response",
        "brak połączenia z serwerem": "connection",
        "niespójne nagłówki HTTP": "invalid-headers",
        "brak publicznego adresu IPv4": "no-public-ipv4",
        "niepotwierdzone przekierowanie": "redirect",
        "nieobsługiwana kompresja": "encoding",
        "niepotwierdzone kodowanie tekstu": "charset",
        "przekroczony rozmiar strony": "size-limit",
        "nieobsługiwany typ odpowiedzi": "content-type",
        "brak dostępnego tekstu": "no-visible-text",
        "niepotwierdzona odpowiedź serwera": "invalid-response",
    }.get(match[1], "page-read-failure")


def source_issue(view, url):
    """Distinguish a missing read from a missing UI observation without exposing page text."""
    if not view.text:
        return "ui-answer-not-visible"
    if "Porównuję wyłącznie dwa wskazane adresy" not in view.text:
        return "ui-comparison-not-visible"
    host = urlsplit(url).hostname
    number = next((i for i in (1, 2) if f"Otwórz źródło {i} · {host}" in view.buttons), None)
    if not number:
        failure = read_issue(view.text, host)
        if failure:
            return failure
        if ("Sprawdziłem publiczne strony (2 " in view.text
                or ("Sprawdziłem publiczne strony (1 " in view.text and "Nie odczytałem " in view.text)):
            return "ui-source-button-not-visible"
        for label, code in (("limit", "rate-limit"), ("błąd odczytu", "page-read-failure"),
                            ("brak pasującej treści", "no-matching-content"),
                            ("Bez próby odczytu:", "page-not-read")):
            if re.search(re.escape(label) + r" [1-9]", view.text):
                return code
        return "no-confirmed-link"
    if not button_matches(view, number, url):
        return "wrong-source-link"
    marker = f"[S{number}]"
    match = re.search(r"(?m)^" + re.escape(marker) + r" „([^\n]{30,350})”", view.text)
    if not match:
        return "ui-quotation-not-visible"
    quote = match[1]
    if not re.search(r"\bgltf\b", quote, re.I) or not re.search(r"\btextures?\b", quote, re.I):
        return "quotation-missing-topic"
    if not view.previews:
        return "ui-no-preview"
    page = next((p for p in view.previews if url in p.splitlines()), None)
    if page is None:
        return "ui-missing-preview-url" if not any(host in p for p in view.previews) else "different-preview-url"
    if "źródło " + marker not in page:
        return "wrong-preview-source-number"
    if quote not in page:
        return "preview-quotation-mismatch"
    return "matched"


def trace_comparison(view):
    """Only numeric counts and checks of known UI elements. No captured content."""
    header = view.text.split("„", 1)[0]
    print("DIAG pair", "answer-chars", len(view.text), "controls", len(view.buttons),
          "previews", len(view.previews), "preview-chars", [len(p) for p in view.previews],
          "quotes", [len(q) for q in re.findall(r'(?m)^\[S[12]\] „([^\n]+)”', view.text)],
          "reported", re.findall(r'Sprawdziłem publiczne strony \(([0-3]) ', header),
          "coverage", re.findall(r'(?:limit|błąd odczytu|brak pasującej treści|powtórzona strona) ([0-5])',
                                header), flush=True)


def stopped(view):
    return ("Odczyt przerwany. Nie zapisałem niepełnej odpowiedzi." in view.text
            and not view.buttons and not view.links and not view.previews and "https://" not in view.text)


def documented_pair(view):
    return (source_position(view, BLENDER) == 1 and source_position(view, GODOT) == 2
            and "Sprawdziłem publiczne strony (2 " in view.text and
            "Porównuję wyłącznie dwa wskazane adresy" in view.text)


class Report:
    def __init__(self, platform):
        self.platform = platform
        self.rows = []

    def step(self, name, ok, reason="unconfirmed", state="FAIL"):
        row = {"check": name, "state": "PASS" if ok else state}
        if not ok:
            row["reason"] = reason
        self.rows.append(row)
        print(row["state"], name, row.get("reason", ""), flush=True)
        return bool(ok)

    def save(self):
        target = Path("result") / ("research-online-" + self.platform + ".json")
        target.parent.mkdir(exist_ok=True)
        ok = bool(self.rows) and all(item["state"] == "PASS" for item in self.rows)
        summary = {"platform": self.platform, "verified": ok, "checks": self.rows}
        target.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        return 0 if ok else 1


def restored_pair(view, original, first, second):
    if ("Wróciłem do ostatniego zachowanego researchu" not in view.text
            or "Bez ponownego wyszukiwania" not in view.text):
        return False
    # Match the exact previously displayed excerpts within their own source
    # blocks. Returning two links alone cannot satisfy preservation of evidence.
    blocks = re.split(r"(?m)^\[S([1-9])\] ", view.text)
    if len(blocks) != 5 or blocks[1] != "1" or blocks[3] != "2":
        return False
    for number, url in enumerate((first, second), 1):
        block = blocks[2 * number]
        quote = source_quote(original, number)
        if not block.startswith(url + "\n") or not quote or "„" + quote + "”" not in block:
            return False
    return True


def cancel_and_restore(driver, report, pair, prompt, first, second, prefix=""):
    interrupted = driver.cancel(prompt)
    did_stop = report.step(prefix+"cancel-active-read", stopped(interrupted),
                           "no-observed-interruption-or-partial-answer")
    if not did_stop:
        report.step(prefix+"restore-previous-order", False, "read-did-not-stop", "NOT_RUN")
        return
    prior = driver.send(RESUME, ("Wróciłem do ostatniego zachowanego researchu",
                                 "Nie ma potwierdzonego researchu"))
    report.step(prefix+"restore-previous-order", restored_pair(prior, pair, first, second),
                "lost-evidence-or-wrong-request")


def independent_pair(driver, report, python_link):
    """Test cancellation separately when the Blender request was denied.

    Never retry a blocked host or turn a failed primary pair into a pass.
    Both URLs are fixed public documents on the two verified origins.
    """
    if python_link not in (PYTHON, PYTHON_ALT):
        return
    prompt = f"Porownaj strony {python_link} i {GODOT_FILES} na temat file path"
    reverse = f"Porownaj strony {GODOT_FILES} i {python_link} na temat file path"
    view = driver.send(prompt, ("Porównuję wyłącznie dwa wskazane adresy",), preview=True)
    trace_comparison(view)
    criteria = (source_position(view, python_link, FILE_TERMS) == 1
                and source_position(view, GODOT_FILES, FILE_TERMS) == 2
                and "Sprawdziłem publiczne strony (2 " in view.text
                and "Porównuję wyłącznie dwa wskazane adresy" in view.text)
    if not report.step("independent-python-godot-pair", criteria, "incomplete-independent-pair"):
        for name in ("independent-cancel-active-read", "independent-restore-previous-order"):
            report.step(name, False, "no-independent-pair", "NOT_RUN")
        return
    cancel_and_restore(driver, report, view, reverse, python_link, GODOT_FILES, "independent-")


def exercise(driver, report):
    warm = driver.send(WARMUP, ("200 bar = 20 MPa.",))
    report.step("chat-before-network", "200 bar = 20 MPa." in warm.text)
    py = driver.send(ASK_PYTHON, ("Python 3.12 KeyError",), preview=True)
    url = python_url(py)
    report.step("docs.python.org", url is not None, "blocked-or-no-confirmed-definition", "UNVERIFIED")
    report.step("python-preview", url is not None and
                any(url in p.splitlines() and PHRASE in p for p in py.previews), "missing-live-preview")
    if url is not None:
        with driver.offline():
            unavailable = driver.send(REFRESH, ("Nie potwierdziłem ponownego odczytu",
                                                "Ponowny odczyt tego samego publicznego źródła",
                                                "Limit ponownego odczytu"))
            report.step("offline-refusal", driver.outage_seen() and
                        "Nie potwierdziłem ponownego odczytu" in unavailable.text
                        and "Zachowuję poprzednie fragmenty" in unavailable.text
                        and "Ponowny odczyt tego samego" not in unavailable.text,
                        "missing-outage-proof-or-stale-result")
            local = driver.send(QUOTE, ("Znalazłem ten cytat", "Nie znalazłem tego cytatu",
                                        "Potrzebuję odpowiedzi", "Brakuje oznaczeń"))
            report.step("offline-verified-quote", "Znalazłem ten cytat w zapisanym fragmencie [S1]" in local.text
                        and "bez ponownego pobierania stron" in local.text and button_matches(local, 1, url),
                        "lost-or-unconfirmed-previous-capture")
        recovered = driver.send(REFRESH, ("Ponowny odczyt tego samego publicznego źródła",))
        report.step("retry-after-network", "Ponowny odczyt tego samego publicznego źródła" in recovered.text
                    and url in recovered.text and "Nowy:" in recovered.text, "refresh-not-confirmed")
    else:
        for name in ("offline-refusal", "offline-verified-quote", "retry-after-network"):
            report.step(name, False, "no-initial-python-capture", "NOT_RUN")

    pair = driver.send(COMPARE, ("Porównuję wyłącznie dwa wskazane adresy",), preview=True)
    trace_comparison(pair)
    for site in (BLENDER, GODOT):
        report.step(urlsplit(site).hostname, source_position(pair, site) is not None,
                    source_issue(pair, site), "UNVERIFIED")
    usable = report.step("two-documented-sources", documented_pair(pair), "incomplete-or-unverified-pair")
    if usable:
        cancel_and_restore(driver, report, pair, CANCEL, BLENDER, GODOT)
    else:
        # Diagnostic only. Neither local recall nor a direct HTTP probe can
        # replace a missing preview, body, or link in the original UI reply.
        if hasattr(driver, "diagnose"):
            driver.diagnose()
        for name in ("cancel-active-read", "restore-previous-order"):
            report.step(name, False, "no-initial-pair", "NOT_RUN")
        if (url is not None and source_issue(pair, BLENDER) == "http-403"
                and source_position(pair, GODOT) == 1):
            independent_pair(driver, report, url)
