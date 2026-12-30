"""Cross-check local follow-ups, anchors and repeated reads using synthetic conversations.

Run with --python to check the native Windows client, --jar /path/to/org-json.jar
for dual runtime checks on a desktop or --android on a disposable
emulator with the test-only classes installed. This tests the local components.
It complements, and does not replace, UI and real restart tests.
"""
import argparse
from hashlib import sha256
from collections import Counter
from contextlib import closing
from io import BytesIO
import json
import os
from pathlib import Path
import random
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bob-python"))
import advice059 as advice  # noqa: E402
import everyday059 as everyday  # noqa: E402
import project_context059 as local  # noqa: E402

CLASS = "pl.localagent.ai.TestFollowups059"
SOURCES = ("NaturalChat", "Everyday059", "Units058", "Calendar058", "Advice059",
           "ProjectReadPolicy", "ProjectContext059", "LearningReport056", "PersonalMemory", "LocalTasks058", "Dialogue059")


class Fixture:
    """A synthetic file interface. Nothing from a user's workspace is read."""

    def __init__(self, case):
        self.body = case.get("body", "")
        self.name = case.get("path", "mathdemo.py")
        self.reads = 0

    def path(self, requested):
        assert self.name == requested
        return self

    def is_file(self):
        return True

    def open(self, mode):
        assert mode == "rb"
        self.reads += 1
        return BytesIO(self.body.encode("utf-8"))


def record(db, row):
    db.execute("INSERT INTO lessons(task,lesson,evidence) VALUES(?,?,?)",
               (row["task"], row["lesson"], json.dumps(row["evidence"])))


def run(case):
    folder = Fixture(case)
    out, anchor = [], None
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE lessons(id INTEGER PRIMARY KEY,task TEXT,lesson TEXT,evidence TEXT)")
        db.execute("CREATE TABLE chat_options(name TEXT PRIMARY KEY,value TEXT)")
        for row in case.get("lessons", []):
            record(db, row)
        for turn in case["turns"]:
            if "add" in turn:
                record(db, turn["add"])
            if "body" in turn:
                folder.body = turn["body"]
            text = turn["text"]
            before = folder.reads
            action = advice.request(text, anchor)
            if action is not None:
                answer, anchor = advice.apply(db, action, anchor)
            else:
                prev = anchor.get("context") if anchor and anchor.get("kind") == "everyday059" else None
                result = everyday.run(text, prev)
                if result:
                    answer, context = result
                    anchor = {"kind": "everyday059", "context": context} if context else None
                else:
                    request = local.request(text, anchor)
                    if request:
                        answer, detail = local.run(folder, turn.get("project", "A"), request, anchor)
                        anchor = detail or {"kind": "project_read"}
                    else:
                        answer, anchor = "", None
            anchor = json.loads(json.dumps(anchor))
            out.append({"answer": answer, "anchor": anchor, "reads": folder.reads-before,
                        "muted": sorted(advice._muted(db))})
    return out


def turn(text, expect, reads=0, **extra):
    return {"text": text, "expect": expect, "expected_reads": reads, **extra}


def lesson(task, source="Local material generator", success=True):
    return {"task": task, "lesson": "Sprawdzone w lokalnej próbie.",
            "evidence": {"source": source, "result": "success" if success else "failed",
                         "repo": "QA_SYNTHETIC", "job_id": "QA_ID", "run_id": "QA_ID"}}


def pages():
    for path in ("mathdemo.py", "zażółć.gd"):
        for nl in ("\n", "\r", "\r\n"):
            for op, symbol, result, repeated in (("+", "+", 9, 12), ("-", "−", 3, 0), ("*", "×", 18, 36), ("/", "÷", 2, 1)):
                for same in (True, False):
                    a, b = "a", ("a" if same else "b")
                    expression = f"return {a} {op} {b}"
                    demonstration = f"6 {symbol} {6 if same else 3} = {repeated if same else result}."
                    body = nl.join(["# początek", "    " + expression, "# 3", "# 4", "# koniec", ""])
                    for wide in (False, True):
                        if wide:
                            body = body.replace("# początek", "# " + "x" * 280)
                        turns = [
                            turn(f"Pokaż wiersze 1–2 w pliku „{path}”.", expression, 1),
                            turn("Bob, nie rozumiem.", demonstration, 1),
                            turn("Pokaż wiersze 5–3", "do 40 wierszy"),
                            turn("Nie rozumiem", "Pokaż wiersz 1"),
                            turn("A następne 2?", "Odczyt wierszy 3–4", 1),
                            turn("Który to plik?", "wiersze 3–4 z 5"),
                            turn("Co robi ten kod?", "nie rozpoznałem", 1),
                            turn("Pokaż wiersz 6", "Nie ma takiego wiersza", 1),
                            turn("Pokaż poprzednie 2 wiersze", expression, 1),
                            turn("Pokaż przykład", demonstration, 1),
                            turn("A kolejne 99 wierszy?", "do 40 wierszy"),
                            turn("Pokaż wiersz 1", "Plik zmienił się", 1, body=body+"# zmiana"),
                            turn("Pokaż wiersz 2", "Najpierw odczytaj"),
                            turn(f"Pokaż plik {path}", expression, 1),
                            turn("A następne 2?", "Najpierw odczytaj", project="B"),
                            turn("Nie rozumiem", ""),
                        ]
                        yield "pages", {"path": path, "body": body, "turns": turns}


def solutions():
    choices = (("Pierwsze", "Numer 1", "1"), ("Drugie", "nr 2", "2"), ("Trzecie", "Mam na myśli trzecie.", "3"))
    source_pairs = (("Local material generator", "Generator utworzył materiał."),
                    ("GitHub Actions", "Potwierdzenie dotyczy tylko wykonanych kroków."),
                    ("GitHub Actions image report", "Zgodność z opisem trzeba ocenić osobno."),
                    ("Windows Sandbox guest report (user confirmed)", "potwierdzenie wyniku jednej próby"),
                    ("Other", "Nie wiem, co dokładnie sprawdzono."))
    tasks = ["Materiał PBR brick", "Materiał PBR wood", "Materiał PBR concrete"]
    for source, plain in source_pairs:
        initial = [lesson(task, source) for task in reversed(tasks)]
        for position, items in enumerate(choices, 1):
            target = f"{position}. {tasks[position-1]}"
            updated = "GitHub Actions" if source != "GitHub Actions" else "Local material generator"
            for choice in items:
                turns = [
                    turn("Pokaż sprawdzone rozwiązania dla PBR", target),
                    turn("Co potwierdza test?", "Które rozwiązanie"),
                    turn("Nr 9", "Podaj numer"),
                    turn(choice, target, add=lesson("Niepowiązana próba")),
                    turn("Co to znaczy w praktyce?", plain),
                    turn("Jak to sprawdziłeś?", target),
                    turn("Nie rozumiem", "nie jest już aktualna", add=lesson(tasks[position-1], updated)),
                    turn("Pokaż sprawdzone rozwiązania dla PBR", tasks[position-1]),
                    turn("Odrzuć rozwiązanie 1", "Wyłączyłem"),
                    turn("Pokaż odrzucone rozwiązania", tasks[position-1]),
                    turn("Nie rozumiem", "wyłączony z podpowiedzi"),
                    turn("Przywróć rozwiązanie 1", "Przywróciłem"),
                    turn("Pokaż odrzucone rozwiązania", "nie ma odrzuconych"),
                ]
                yield "solutions", {"lessons": initial, "turns": turns}


def mixed():
    rng = random.Random(590301)
    # Contiguous blocks are interleaved with unrelated turns. No hidden
    # fallback is allowed to recover a file or evidence from a previous block.
    for _ in range(32):
        turns = []
        for _ in range(12):
            n = rng.randint(1, 2000)
            blocks = (
                [turn(f"Przelicz {60*n} litrów na godzinę. Tylko liczbę.", "Na jaką jednostkę"),
                 turn("Nie rozumiem", "Podaj jednostkę docelową"), turn("Na litry na minutę.", str(n), exact=True),
                 turn("A 180?", "3", exact=True), turn("Pokaż wiersz 2", "Najpierw odczytaj")],
                [turn("Pokaż plik mathdemo.py", "return a + b", 1), turn("Nie rozumiem", "6 + 3 = 9.", 1),
                 turn("Zmieńmy temat", ""), turn("Pokaż wiersz 1", "Najpierw odczytaj")],
                [turn("Pokaż sprawdzone rozwiązania", "Rozwiązania z potwierdzonym wynikiem"),
                 turn("Nie rozumiem", "Które rozwiązanie"), turn("Drugie", "2. Materiał PBR brick"),
                 turn("Wyjaśnij prościej", "Generator utworzył materiał."), turn("2", "")],
                [turn("Ile dni od 28 lutego 2028 do 1 marca 2028?", "2 dni."),
                 turn("Nie rozumiem", "29 lutego"), turn("Co słychać?", ""), turn("A dzień później?", "")],
            )
            turns.extend(rng.choice(blocks))
        yield "mixed", {"body": "return a + b\n", "lessons": [lesson("Materiał PBR brick"), lesson("Materiał PBR wood")],
                        "turns": turns}


def boundaries():
    for marker in ("sekret", "klucz-api", "klucz_api", "ha\u200bsło", "to\u200cken",
                   "QA@exam\u200bple.invalid", "QA@exam\nple.invalid", "klucz\u202fAPI", "numer\u00a0karty"):
        for field in ("task", "lesson"):
            for prefix in ("", "x" * 250 + " "):
                row = lesson("Wynik testu")
                row[field] = prefix + marker + " QA_MARKER"
                yield "privacy", {"lessons": [row], "turns": [
                    turn("Pokaż sprawdzone rozwiązania", "Nie mam pasujących, potwierdzonych rozwiązań"),
                    turn("Odrzuć rozwiązanie 1", "Niczego nie zmieniłem.")]}
    for n in (178, 179, 180):
        body = "x" * n + "🏁\n"
        yield "boundaries", {"body": body, "turns": [
            turn("Pokaż plik mathdemo.py", "x" * n + ("🏁" if n == 178 else ""), 1)]}
    yield "boundaries", {"body": ("🏁"*80 + "\n") * 35, "turns": [
        turn("Pokaż plik mathdemo.py", "Pokazano początek pliku.", 1),
        turn("Który to plik?", "wiersze 1–15 z 35."),
        turn("Pokaż kolejne wiersze", "Odczyt wierszy 16–30", 1),
        turn("Pokaż poprzednie wiersze", "Odczyt wierszy 1–15", 1)]}


def cases():
    yield from pages()
    yield from solutions()
    yield from mixed()
    yield from boundaries()


def command(args, folder):
    if args.android:
        check = subprocess.run(["adb", "shell", "getprop", "ro.kernel.qemu"], capture_output=True, check=True)
        if check.stdout.strip() != b"1":
            raise RuntimeError("Only a disposable Android emulator is supported")
        return ["adb", "shell", "-T", "CLASSPATH=/data/local/tmp/bob-tests.apk", "app_process",
                "/system/bin", CLASS, "--replay"]
    source = ROOT / "bob-android" / "src" / "pl" / "localagent" / "ai"
    files = [source / f"{n}.java" for n in SOURCES] + [ROOT / "bob-android" / "TestFollowups059.java"]
    subprocess.run(["java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-encoding", "UTF-8", "-d", folder,
                    "-cp", str(args.jar), *(str(p) for p in files)], check=True, timeout=90)
    return ["java", "-Xmx96m", "-cp", folder + os.pathsep + str(args.jar), CLASS, "--replay"]


def check(args):
    examples = list(cases())
    if args.python:
        rows = [None] * len(examples)
    else:
        data = "".join(json.dumps(case, ensure_ascii=False) + "\n" for _, case in examples)
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run(command(args, folder), input=data, capture_output=True, encoding="utf-8", timeout=240)
            if result.returncode:
                raise RuntimeError(result.stderr[:1200])
        rows = result.stdout.splitlines()
        assert len(rows) == len(examples)
    failures, turns = Counter(), Counter()
    clues = {}
    digest = sha256()
    for (group, case), line in zip(examples, rows):
        py = run(case)
        other = json.loads(line) if line is not None else [None] * len(py)
        assert len(py) == len(other) == len(case["turns"])
        # A compact cross-job fingerprint of the complete synthetic trace, including
        # hidden state, muted identifiers and read counts. No user storage is used.
        digest.update(json.dumps([group, case, py], sort_keys=True, separators=(",", ":")).encode("ascii") + b"\n")
        for request, left, right in zip(case["turns"], py, other):
            turns[group] += 1
            if right is not None:
                right["muted"].sort()
            expected = request["expect"]
            answer = left["answer"]
            wrong = ((answer != expected if request.get("exact") or not expected else expected not in answer)
                     or request["expected_reads"] != left["reads"])
            leaked = any(marker in str(left) + str(right) for marker in ("QA_SYNTHETIC", "QA_ID", "QA_MARKER"))
            if not ((right is not None and left != right) or wrong or leaked):
                continue
            if right is None:
                right = {"answer": "no second runtime"}
            fields = tuple(sorted(k for k in left.keys() | right.keys() if left.get(k) != right.get(k)))
            key = (group, "privacy" if leaked else "intent" if wrong else "parity", fields)
            failures[key] += 1
            clues.setdefault(key, (request["text"][:80], expected[:50], answer[:70], right["answer"][:70]))
    if failures:
        raise AssertionError(f"{dict(failures)}; examples {clues}")
    platform = "Python" if args.python else ("Python and Android" if args.android else "Python and JVM")
    print(f"PASS {sum(turns.values())} turns in {len(examples)} conversations × {platform}", dict(turns))
    print("FOLLOWUPS059", digest.hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--python", action="store_true")
    mode.add_argument("--android", action="store_true")
    mode.add_argument("--jar", type=Path)
    check(parser.parse_args())
