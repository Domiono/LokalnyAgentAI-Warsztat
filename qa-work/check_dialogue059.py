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
LABELS = {
    "kilometrów": "km", "litrów": "l", "metrów sześciennych": "m³", "litrów na godzinę": "l/h",
    "miliwatów": "mW", "kilowatów": "kW", "barów": "bar", "sekund": "s", "minut": "min",
    "godzin": "h", "dni": "d", "gramów": "g", "kilogramów": "kg", "ton": "t",
    "metrów kwadratowych": "m²",
}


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
    yield from explanations()
    yield from clarification()


def clarification():
    # Test each known pair with a different missing field, including units
    # containing the Polish separator "na" and case-sensitive SI prefixes.
    for group in GROUPS:
        for src, ka in group:
            for dest, kb in group:
                a, b = LABELS.get(src, src), LABELS.get(dest, dest)
                expected = number(Fraction(180 * ka, kb))
                for prompt, answer, field in (
                    (f"Przelicz 180 {src}. Podaj tylko liczbę.", f"Na jaką jednostkę przeliczyć 180 {a}?", f"Na {dest}."),
                    (f"Przelicz {src} na {dest}. Tylko liczbę.", f"Jaką wartość w {a} mam przeliczyć na {b}?", "180"),
                    (f"Przelicz 180 na {dest}. Tylko liczbę.", f"W jakiej jednostce jest 180? Wynik podam w {b}.", src),
                    ("Przelicz 180. Podaj tylko liczbę.", "Z jakiej jednostki i na jaką przeliczyć 180?", f"{src} na {dest}"),
                    (f"Przelicz na {dest}. Tylko liczbę.", f"Co mam przeliczyć na {b}?", f"180 {src}"),
                ):
                    yield "", prompt, answer
                    result = everyday059.run(prompt)
                    if result:
                        yield result[1] or "", field, expected
    yield "c n 180 l/h ?", "Nie rozumiem.", (
        "Na jaką jednostkę przeliczyć 180 l/h? Podaj jednostkę docelową, np. „na l/min”."
    )
    yield "c n 180 l/h ?", "W kilogramach.", (
        "Nie można przeliczyć jednostek różnych wielkości. Na jaką jednostkę przeliczyć 180 l/h?"
    )
    yield "c n 180 l/h ?", "Na litry na minutę.", "3"
    yield "c n 180 l/h ?", "Ile to 180 litrów na godzinę?", "Na jaką jednostkę przeliczyć 180 l/h?"
    yield "c n 180 l/h ?", "180 litrów na godzinę.", (
        "Na jaką jednostkę przeliczyć 180 l/h? Podaj jednostkę docelową, np. „na l/min”."
    )
    yield "c u ? m cm", "2 kg", "To nie pasuje do wcześniejszych danych. Jaką wartość w m mam przeliczyć na cm?"
    yield "c n ? m cm", "2,5 metra", "250"
    yield "c u 180 ? ?", "180,00 litrów na godzinę", "Na jaką jednostkę przeliczyć 180 l/h?"
    yield "c n ? km/h ?", "90 na m/s", "25"
    yield "c n ? °C °F", "-40", "-40"
    for bad in ("c n ? ? ?", "c x 2 m ?", "c u ? kg h", "c u 180 m cm", "c n ? ? USD",
                "c n 1.2.3 ? l", "c u ? m cm execute", "c u 0 m  ", "y do 1.1"):
        yield bad, "1,5", ""
    for text in ("W Wikipedii?", "Na GitHubie", "Na cm i uruchom", "2,5 kg i zapisz", "Nie zmieniaj",
                 "O czym rozmawialiśmy?", "Przepisz to inaczej"):
        yield "c n 180 l/h ?", text, ""


def explanations():
    yield "d 2001-01-01", "Skąd ten wynik?", (
        "2001-01-01 to poniedziałek. To moja data odniesienia w kalendarzu gregoriańskim."
    )
    for group in GROUPS:
        for a, ka in group:
            for b, kb in group:
                ratio = Fraction(ka, kb)
                n, d = ratio.numerator, ratio.denominator
                source, target = LABELS.get(a, a), LABELS.get(b, b)
                for value in (Fraction(250000), Fraction(-31500), Fraction(0), Fraction(139, 4)):
                    x = number(value)
                    original = f"Przelicz {x} {a} na {b}."
                    _, context = everyday059.run(original)
                    if not context:
                        raise AssertionError(original)
                    raw = value * ratio
                    result = number(raw)
                    rounded = Fraction(result.replace(",", ".")) != raw
                    if n == d:
                        reason = ("Jednostka się nie zmienia." if source == target
                                  else "Obie jednostki mają tę samą wartość.")
                        expected = f"{reason} {x} {source} = {result} {target}."
                    else:
                        relation = f"{d} {source} = {n} {target}. "
                        arithmetic = x + (f" × {n}" if n > 1 else "") + (f" ÷ {d}" if d > 1 else "")
                        expected = relation + arithmetic + (" ≈ " if rounded else " = ") + result + " " + target
                        expected += " (zaokrąglono do 9 miejsc po przecinku)." if rounded else "."
                    yield context, "Jak to policzyłeś?", expected
    for year in (1, 4, 100, 400, 1500, 1582, 1600, 1700, 1900, 1999, 2000, 2001, 2024, 2100, 2200, 2400, 9999):
        begin, end = date(year, 2, 28), date(year, 3, 1)
        amount = (end - begin).days
        note = " Uwzględniłem 29 lutego." if amount == 2 else ""
        unit = "dzień" if amount == 1 else "dni"
        for a, b, delta, sign in ((begin, end, amount, "+"), (end, begin, -amount, "−")):
            yield f"d {b} r {a}", "Skąd ten wynik?", (
                f"{b} − {a} = {delta} {unit}. Nie doliczam dnia początkowego." + note
            )
            yield f"d {b} s {a}", "Pokaż obliczenia.", f"{a} {sign} {amount} {unit} = {b}." + note
        for when in (begin, end):
            delta = when.toordinal() - date(2001, 1, 1).toordinal()
            n = abs(delta)
            direction = "później" if delta >= 0 else "wcześniej"
            yield f"d {when}", "Wyjaśnij wynik.", (
                f"2001-01-01 to poniedziałek. Data {when} wypada {n} dni {direction}. "
                f"{n} = {n//7} × 7 + {n%7}. Wynik to {DAYS[when.weekday()]}."
            )


def device_dates():
    # Explicit civil dates make these examples independent of the test host,
    # local midnight and daylight-saving transitions.
    rng = random.Random(59022026)
    starts = [date(y, 2, 28) for y in (1800, 1900, 2000, 2024, 2028, 2100, 2400)]
    starts += [date(2026, 12, 31), date(2026, 1, 1), date(2026, 3, 28), date(2026, 10, 24), date(2024, 2, 29)]
    starts += [date(1700, 1, 1) + timedelta(days=rng.randrange(365 * 2200)) for _ in range(120)]
    for now in starts:
        source = f"Według zegara urządzenia dziś jest {now}"
        old = "d 2025-02-02"
        for text in ("Który dziś jest?", "Jaki mamy dziś dzień?", "Jaka jest dzisiaj data?", "Jaki mamy dzień?",
                     "Jaką datę dziś mamy?", "Jaką datę mamy dzisiaj?", "Jaki dzień dziś mamy?",
                     "Bob, czy możesz mi powiedzieć, jaką mamy dziś datę?"):
            yield now, old, text, f"{source} ({DAYS[now.weekday()]})."
        for text, n, label in (
            ("Jaki dzień tygodnia był wczoraj?", -1, "Wczoraj"),
            ("Jaka data przedwczoraj?", -2, "Przedwczoraj"),
            ("A jutro?", 1, "Jutro"),
            ("Jaki dzień będzie pojutrze?", 2, "Pojutrze"),
            ("Jaka będzie data za pięć dni?", 5, "Za 5 dni"),
            ("Jaka data za tydzień?", 7, "Za 7 dni"),
            ("Jaki dzień tygodnia był dwa tygodnie temu?", -14, "14 dni temu"),
            ("Jaka data była jeden dzień temu?", -1, "1 dzień temu"),
        ):
            end = now + timedelta(days=n)
            yield now, old, text, f"{label} — {end} ({DAYS[end.weekday()]}). {source}."
        delta = rng.randrange(2, 1400)
        end = now + timedelta(days=delta)
        day = f"{end.day} {MONTHS[end.month-1]}"
        result = f"{source}. Od {now} do {end}: {delta} dni. Różnica dat (bez doliczania dnia początkowego)."
        yield now, old, f"Ile dni zostało do {day} {end.year}?", result
        yield now, old, f"Ile dni od dziś do {end}?", result
        yield now, old, f"Ile dni do {day}?", "Podaj też rok, żebym mógł obliczyć różnicę dat."
        yield now, f"y do {end.day}.{end.month}", "Nie rozumiem.", (
            f"Potrzebuję pełnego roku dla daty {end.day:02d}.{end.month:02d}. Wpisz cztery cyfry."
        )
        yield now, f"y do {end.day}.{end.month}", f"{end.year%100:02d}", (
            f"Potrzebuję pełnego roku dla daty {end.day:02d}.{end.month:02d}. Wpisz cztery cyfry."
        )
        yield now, f"y do {end.day}.{end.month}", f"W {end.year} roku.", result
        yield date(2031, 1, 1), f"d {now}", f"A do {day}?", f"Podaj też rok, żebym mógł policzyć dni od {now}."
        yield date(2031, 1, 2), f"y do {end.day}.{end.month} {now}", str(end.year), (
            f"Od {now} do {end}: {delta} dni. Różnica dat (bez doliczania dnia początkowego)."
        )
        yield now, f"y od {end.day}.{end.month}", str(end.year), (
            f"{source}. Od {end} do {now}: -{delta} dni. Różnica dat (bez doliczania dnia początkowego). "
            "Data końcowa jest wcześniejsza."
        )
    overflow = "Nieprawidłowa data lub wynik poza zakresem kalendarza."
    yield date.max, "", "Jaka będzie data za dzień?", overflow
    yield date.min, "", "Jaki dzień był wczoraj?", overflow
    yield date.max, "", "Ile dni do 31 kwietnia?", "Nieprawidłowa data kalendarzowa."
    yield date.min, "y do 29.2", "1900", "Nieprawidłowa data kalendarzowa."
    for context, request in (
        ("", "A jutro?"), ("u 1 kg g", "A wczoraj?"), ("d 2025-11-31", "A pojutrze?"),
        ("d 2025-01-01", "A jutro napisz plik"), ("y od 2.2", "2026, zapomnij o tym"),
        ("y do 31.4", "2030"), ("y do 00.3", "2030"), ("", "Ile dni do wakacji?"),
        ("", "Jaki dzień był jutro?"), ("", "Jaki będzie dzień wczoraj?"), ("", "Jaka data za dni?"),
    ):
        yield date(2026, 12, 30), context, request, ""


def run():
    rows = [(None, *sample) for sample in samples()] + list(device_dates())
    source = ROOT / "bob-android" / "src" / "pl" / "localagent" / "ai"
    files = [source/(n+".java") for n in ("Everyday059", "NaturalChat", "Units058", "Calendar058")]
    files.append(Path(__file__).with_name("DialogueProbe059.java"))
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["java", "-XX:-UsePerfData", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-encoding", "UTF-8", "-d", d,
                        *(str(p) for p in files)], check=True, timeout=60)
        java = subprocess.run(["java", "-XX:-UsePerfData", "-Xmx96m", "-cp", d, "pl.localagent.ai.DialogueProbe059"],
                              input="".join(f"{day or ''}\t{c}\t{t}\n" for day, c, t, _ in rows), capture_output=True,
                              encoding="utf-8", timeout=120)
        if java.returncode:
            raise RuntimeError(java.stderr[:1200])
    answers = java.stdout.splitlines()
    if len(answers) != len(rows):
        raise AssertionError(f"Expected {len(rows)} answers but received {len(answers)}")
    errors = []
    for (day, context, question, expected), line in zip(rows, answers):
        answer, anchor = everyday059.run(question, context, today=day) or ("", "")
        if answer != expected or line != f"{answer}\t{anchor or ''}":
            errors.append((str(day), context, question, expected, answer, line))
    if errors:
        raise AssertionError(f"{len(errors)} mismatches, first 5: {errors[:5]}")
    print(f"PASS {len(rows)} cases × Python and JVM, independent values and identical contexts")


if __name__ == "__main__":
    run()
