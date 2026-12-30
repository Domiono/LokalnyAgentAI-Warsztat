"""Audit one full synthetic Android and Windows run against named behaviors.

Read the raw console logs of one exact revision with the matching checkout.
The criteria below require whole suites on both clients. UI runner assertions
check expected output before producing each fingerprint. Do not mix retries.
This checks transcript coverage, not job status, semantics or release readiness.
"""
import argparse
import json
from pathlib import Path
import re
from compare_turns059 import compare, expected, inputs, read
from scenarios import cases
from turn_fingerprint059 import fingerprint

# 1-based inclusive intervals. A single goal with many assertions counts once.
# Neither a new test nor a second platform or a retry is a separate capability.
GOALS = (
    ("rozmowa", "rozmowa", 1, 7, "Kontynuowanie przeliczeń z zachowaniem jednostek i formatu"),
    ("rozmowa", "kontekst", 22, 29, "Wyjaśnianie dat i uzupełnianie brakującego roku"),
    ("rozmowa", "kontekst", 1, 13, "Wyjaśnianie fragmentu pliku i wracanie do poprzedniego zakresu"),
    ("rozmowa", "rozmowa", 11, 15, "Odrzucenie i przywrócenie poznanego rozwiązania"),
    ("rozmowa", "kontekst", 30, 35, "Wyjaśnienie, skąd wiadomo, że rozwiązanie zadziałało"),
    ("rozmowa", "kontekst", 36, 45, "Wskazanie źródła odpowiedzi z notatki oraz jej sprostowanie"),
    ("internet", "internet", 1, 4, "Porównanie stron i powrót do odczytanego źródła"),
    ("internet", "zrodla", 1, 7, "Weryfikacja cytatu w treści strony"),
    ("internet", "zrodla", 8, 16, "Ocena rozbieżności wartości i niezależności źródeł"),
    ("koordynator", "trace_docs", 1, 8, "Dopasowanie wyjątku do kodu i dokumentacji po restarcie"),
    ("koordynator", "programowanie", 1, 5, "Rozpoznanie konfliktu Git, kontrola JSON i cofnięcie wyboru"),
    ("koordynator", "funkcje", 1, 12, "Sprawdzenie prostego wzoru w pliku i w propozycji zmiany"),
    ("koordynator", "diagnoza", 1, 12, "Odtworzenie i naprawa dzielenia przez zero w Pythonie i GDScript"),
    ("koordynator", "regresja", 1, 12, "Zapisywanie i powtarzanie przykładów dla funkcji po restarcie"),
    ("koordynator", "dopasowanie", 1, 16, "Dopasowanie poprawki do zapisanych przykładów"),
    ("koordynator", "pytania", 1, 14, "Pytanie o dodatkowy wynik rozróżniający możliwe poprawki"),
    ("koordynator", "zestaw", 1, 12, "Powtórzenie zapisanych testów w kilku plikach projektu"),
    ("koordynator", "korekta", 1, 13, "Sprostowanie przykładu i wykrycie utraconego zaliczenia"),
    ("koordynator", "ustawienia", 1, 8, "Kontrola jawnych ustawień Godota i limitu kroków fizyki"),
    ("koordynator", "pamiec", 1, 3, "Porównanie wymagań modeli z pamięcią dostępną dla aplikacji"),
    ("grafika", "grafika", 1, 3, "Wprowadzanie wymiarów modelu i wskazanie brakującego wymiaru"),
    ("grafika", "grafika", 4, 8, "Podgląd materiału na kuli z wyborem oświetlenia"),
    ("grafika", "materialy", 1, 10, "Edycja parametrów ostatniego materiału PBR"),
    ("grafika", "szkice", 1, 10, "Oglądanie szkicu z różnych stron bez Blendera"),
    ("grafika", "edytor", 1, 10, "Zmiana wymiarów, koloru i materiału istniejącego szkicu"),
    ("grafika", "wersje", 1, 10, "Porównanie i przywracanie wersji szkicu"),
    ("grafika", "powierzchnie", 1, 10, "Nakładanie wybranych map na podgląd obiektu"),
    ("grafika", "tekstury", 1, 10, "Tworzenie map na podstawie materiału obiektu"),
    ("grafika", "render", 1, 10, "Przygotowanie recepty i oddzielnej paczki map do renderowania"),
    ("grafika", "silniki", 1, 10, "Dobór narzędzia z uwzględnieniem wykluczeń w poleceniu"),
    ("grafika", "obrazy", 1, 10, "Wczytanie lokalnego opisu obrazu i kontrola jego parametrów"),
)
WEB = ("internet", "zrodla")


def check_catalog():
    assigned = set()
    for owner, suite, start, end, label in GOALS:
        if not (1 <= start <= end <= len(cases(suite))):
            raise ValueError(f"{label} has an invalid range")
        indexes = {(suite, pos) for pos in range(start, end + 1)}
        if indexes & assigned:
            raise ValueError("Transcript evidence counted twice")
        assigned |= indexes
    if {r[1] for r in GOALS} != set(expected()) | set(WEB):
        raise ValueError("Transcript inventory has changed")


def web_confirmed(paths):
    """Desktop web trials intercept pages separately and report a final marker."""
    complete = set()
    for path in inputs(paths):
        with path.open(encoding="utf-8-sig", errors="replace") as stream:
            for line in stream:
                match = re.search(r"\bPASS Chromium (internet|zrodla) (\d+) chat turns with (\d+) reads\s*$", line)
                if match:
                    name, turns, reads = match.groups()
                    if int(turns) != len(cases(name)) or int(reads) != {"internet": 4, "zrodla": 2}[name]:
                        raise ValueError("Wrong number of offline evidence steps")
                    complete.add(name)
    return complete


def report(rows, chromium_web):
    check_catalog()
    comparison = compare(rows, expected())
    complete = {name for name, result in comparison["suites"].items() if result["paired"] == result["expected"]}
    for name in WEB:
        if name in chromium_web and all(rows.get((name, i, "android"), {}).get("input") == fingerprint(row["input"])
                                        for i, row in enumerate(cases(name))):
            complete.add(name)
    items = [dict(owner=owner, suite=suite, start=start, end=end, label=label, complete=suite in complete)
             for owner, suite, start, end, label in GOALS]
    return dict(covered=sum(1 for r in items if r["complete"]), total=len(items), evidence=items,
                complete_suites=sorted(complete), paired=comparison["totals"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("logs", nargs="+", type=Path)
    args = cli.parse_args()
    summary = report(read(args.logs), web_confirmed(args.logs))
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if summary["covered"] != summary["total"]:
        raise SystemExit(1)
