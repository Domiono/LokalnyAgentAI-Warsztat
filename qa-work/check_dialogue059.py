"""Reproducible, offline differential test for the two local dialogue engines.

Run from the repository root with Python 3.10+ and JDK 17+:
    python qa-work/check_dialogue059.py
No phone, network or model is required. This is separate from target UI tests.
"""
from datetime import date, timedelta
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
import random
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bob-python"))
import everyday059  # noqa: E402

MONTHS = "stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia".split()
DAYS = "poniedziałek wtorek środa czwartek piątek sobota niedziela".split()
GROUPS = (
    (("mm", 1), ("cm", 10), ("m", 1000), ("kilometrów", 1000000)),
    (("ml", 1), ("litrów", 1000), ("metrów sześciennych", 1000000), ("cm³", 1)),
    (("l/min", 60), ("litrów na godzinę", 1), ("m³/h", 1000)),
    (("miliwatów", 1), ("W", 1000), ("kilowatów", 1000000), ("MW", 1000000000)),
    (("mPa", 1), ("Pa", 1000), ("barów", 100000000), ("MPa", 1000000000)),
    (("m/s", 18), ("km/h", 5)),
    (("sekund", 1), ("minut", 60), ("godzin", 3600), ("dni", 86400)),
    (("gramów", 1), ("kilogramów", 1000), ("ton", 1000000)),
    (("mm²", 1), ("cm²", 100), ("metrów kwadratowych", 1000000), ("ha", 10000000000)),
)


def number(n):
    with localcontext() as context:
        context.prec = 45
        exact = Decimal(n.numerator) / Decimal(n.denominator)
        rounded = exact.quantize(Decimal("0.000000001"))
        if not rounded and exact:
            return "Wynik po zaokrągleniu byłby zerem. Wybierz mniejszą jednostkę."
        return format(rounded, "f").rstrip("0").rstrip(".").replace(".", ",") if rounded else "0"


def samples():
    rng = random.Random(59012026)
    for group in GROUPS:
        for a, ka in group:
            for b, kb in group:
                for _ in range(8):
                    raw = rng.randint(-99999999, 99999999)
                    n = Fraction(raw, 10 ** rng.randrange(7))
                    amount = number(n)
                    yield "", f"Przelicz {amount} {a} na {b}. Podaj tylko liczbę.", number(n * ka / kb)
                    yield "", f"Bob, ile {b} to {amount} {a}? Podaj tylko liczbę.", number(n * ka / kb)
    for _ in range(1500):
        day = date(1600, 1, 1) + timedelta(days=rng.randrange(365 * 2200))
        named = f"{day.day} {MONTHS[day.month-1]} {day.year}"
        yield "", f"W jaki dzień tygodnia wypada {named}?", f"{day} to {DAYS[day.weekday()]}."
        count = rng.randint(2, 2000)
        later = day + timedelta(days=count)
        yield f"d {day}", f"A {count} dni później?", f"{count} dni po {day}: {later} ({DAYS[later.weekday()]})."
        yield f"d {later}", f"A ile dni do {named}?", (
            f"Od {later} do {day}: -{count} dni. Różnica dat (bez doliczania dnia początkowego). "
            "Data końcowa jest wcześniejsza."
        )
    for _ in range(1000):
        value = rng.randint(1, 999999)
        yield "n 180 l/h l/min", f"A {value}?", number(Fraction(value, 60))
        yield f"n {value} l/h l/min", "A w metrach sześciennych na godzinę?", number(Fraction(value, 1000))
        yield f"u {value} kg g", "A w metrach?", "Nie można przeliczyć jednostek różnych wielkości."
        yield f"d 2024-02-{rng.randint(30,99)}", "A tydzień później?", ""


def run():
    rows = list(samples())
    source = ROOT / "bob-android" / "src" / "pl" / "localagent" / "ai"
    files = [source/(n+".java") for n in ("Everyday059", "NaturalChat", "Units058", "Calendar058")]
    files.append(Path(__file__).with_name("DialogueProbe059.java"))
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-encoding", "UTF-8", "-d", d,
                        *(str(p) for p in files)], check=True, timeout=60)
        java = subprocess.run(["java", "-Xmx96m", "-cp", d, "pl.localagent.ai.DialogueProbe059"],
                              input="".join(f"{c}\t{t}\n" for c, t, _ in rows), capture_output=True,
                              encoding="utf-8", timeout=120)
        if java.returncode:
            raise RuntimeError(java.stderr[:1200])
    answers = java.stdout.splitlines()
    if len(answers) != len(rows):
        raise AssertionError(f"Expected {len(rows)} answers but received {len(answers)}")
    errors = []
    for (context, question, expected), line in zip(rows, answers):
        answer, anchor = everyday059.run(question, context) or ("", "")
        if answer != expected or line != f"{answer}\t{anchor or ''}":
            errors.append((context, question, expected, answer, line))
    if errors:
        raise AssertionError(f"{len(errors)} mismatches, first 5: {errors[:5]}")
    print(f"PASS {len(rows)} cases × Python and JVM, independent values and identical contexts")


if __name__ == "__main__":
    run()
