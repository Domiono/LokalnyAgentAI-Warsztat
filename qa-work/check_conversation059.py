"""Cross-check Polish memory commands, writing, names and visible model context.

Use --android on a disposable emulator after the CI test classes have been
loaded, or --jar /path/to/org-json.jar for a desktop JVM. Neither mode downloads
a library. Only synthetic utterances and in-memory JSON are passed to Java.
"""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bob-python"))
import natural_chat as natural  # noqa: E402
import personal_facts059 as facts  # noqa: E402
import personal_memory as memory  # noqa: E402
import writing_check059 as writing  # noqa: E402

CLASS = "pl.localagent.ai.TestConversation059"
NAME = "mam na imię Łukasz."
SAMPLE = [NAME, "lubię zapach lasu", "ocena projektu ⭐", "trasa do Łodzi"]
BASE = (
    ("jak mam na imię", "user_name"), ("a jak ja mam na imię", "user_name"),
    ("jak się nazywam", "user_name"), ("czy pamiętasz, jak się nazywam", "user_name"),
    ("przypomnisz mi, jak mam na imię", "user_name"), ("pamiętasz moje imię", "user_name"),
    ("jakie jest moje imię", "user_name"), ("jak masz na imię", "identity"),
    ("jak się nazywasz", "identity"), ("jakie jest twoje imię", "identity"),
    ("co o mnie pamiętasz", "list"), ("co pamiętasz o mnie", "list"),
    ("co już o mnie pamiętasz", "list"), ("moje preferencje", "list"),
    ("pokaż moją pamięć", "list"), ("przypomnij mi moje imię", "user_name"),
    ("pokaż zapamiętane informacje", "list"), ("napisz krótkie zdanie o lesie", "writing"),
    ("napisz opis lasu w pięciu słowach", "writing"), ("napisz opis.py", ""),
    ("napisz funkcję zwracającą tekst", ""), ("napisz do pliku", ""),
    ("napisz od nowa", "follow"), ("jeszcze krócej", "follow"),
    ("zacznijmy od nowa", "reset_context"), ("zmieńmy temat", "reset_context"),
    ("zresetuj kontekst rozmowy", "reset_context"), ("zacznijmy rozmowę od nowa", "reset_context"),
    ("nowy temat", "reset_context"), ("nie zapamiętuj tego", ""),
    ("nie zmieniajmy tematu", ""), ("zmieńmy temat, co to jest fotosynteza", ""),
    ("nie zaczynajmy od nowa", ""), ("jak mam na imię w grze", ""),
    ("jak masz na imię według modelu", ""), ("zapomnijmy o tym", ""),
    ("jak wyczyścić zapamiętane informacje", ""), ("co pamiętasz o tym projekcie", ""),
    ("pytam, czy możesz zapamiętać, że mam na imię Ola", ""), ("nie zapomnij o kocie", ""),
    ("jak mam na imei", "user_name"), ("jak się nazyawm", "user_name"),
    ("co o mnie pameitasz", "list"), ("pokaż moją paimeć", "list"),
    ("usuń zapamietnae informacje", ""), ("zapamiteaj że mam na imię Ola", ""),
    ("zapomnji że mam na imię Łukasz", ""), ("zreisuj kontekst rozmowy", ""),
)


def cases():
    for phrase, target in BASE:
        for prefix in ("", "Bob, ", "Hej Bob, ", "Cześć, Bobie, ", "Proszę, ", "Witaj, Bob, proszę, "):
            for form in (str.lower, str.upper, memory.fold, lambda s: unicodedata.normalize("NFD", s)):
                for gap in (" ", "  ", "\u00a0"):
                    text = form(prefix + phrase + "?").replace(" ", gap)
                    yield "phrases", {"text": text, "notes": SAMPLE}, target
    for gap in (" ", "  ", "\u00a0", "\u202f", "\t"):
        for prefix in ("", "Bob, ", "Hej, Bob, proszę, "):
            for text, action in (
                ("Zapamiętaj, że lubię kawę.", "save"), ("Zapisz w pamięci: moje imię to Ola", "save"),
                ("Znajdź w pamięci zapach", "search"), ("Pokaż zapamiętane informacje", "list"),
                ("Czy mógłbyś zapamiętać, że moje imię to Ola?", "save"),
                ("Zamiast mam na imię Łukasz, zapamiętaj, że mam na imię Ewa.", "correct"),
                ("Zapomnij, że mam na imię Łukasz.", "forget"), ("Usuń zapamiętane informacje", "clear"),
                ("Zamiast mam na imię Łukasz, zapamiętaj, że mam na imię Łukasz.", "correct"),
                ("Zapamiętaj, że numer 00000000000", "sensitive"),
                ("Zapamiętaj, że ha\u200bsło przykład", "sensitive"),
                ("Zapamiętaj, że klucz API przykład", "sensitive"),
            ):
                yield "commands", {"text": (prefix + text).replace(" ", gap), "notes": SAMPLE}, action
    for symbol in ("😀", "⚙️", "ó", "ﬁ"):
        for size in (117, 118, 119, 120, 121, 149, 150, 151, 298, 299, 300, 301):
            note = symbol * size
            for prefix, act in (("Zapamiętaj, że ", "save"), ("Znajdź w pamięci ", "search"),
                                ("Zamiast mam na imię Łukasz, zapamiętaj, że ", "correct")):
                yield "unicode", {"text": prefix + note, "notes": SAMPLE}, act
    for i, notes in enumerate((
        [], ["mam na imię Anna", "mam na imię Ewa."], ["nazywam się Ida", "moje imię to Ida"],
        ["api_key przykład", NAME], ["nazywam się Lena", "brat ma na imię Piotr."],
        ["😀" * 250 + str(j) for j in range(8)],
        ["Informacja " + str(j) for j in range(20)],
    )):
        for t, target in (("Jak mam na imię?", "user_name"), ("Pokaż moją pamięć", "list"),
                          ("Znajdź w pamięci Anna", "search"), ("Usuń poufne wpisy z pamięci", "clear_sensitive"),
                          ("Zapamiętaj, że lubię czytać.", "save"), ("Zacznijmy od nowa", "reset_context")):
            yield f"notes-{i}", {"text": t, "notes": notes}, target
    yield from windows()
    yield from writing_examples()
    yield from storage_examples()
    yield from personal_examples()
    yield from reference_examples()


def reference_examples():
    # These are generated dialogue histories. No app data enters the probe.
    cases = (
        ("Jak się nazywa mój pies?", "Mój pies ma na imię Łatek.", "Twój pies ma na imię Łatek.", "Mój pies nazywa się Bruno."),
        ("Jaki kolor ma moja bluza?", "Moja bluza jest różowa.", "Twoja bluza jest różowa.", "Moja bluza jest biała."),
        ("Jaka jest moja ulubiona gra?", "Moja ulubiona gra to szachy.", "Twoja ulubiona gra to szachy.", "Moja ulubiona gra to Sudoku."),
        ("Jaką kawę piję?", "Piję czarną kawę.", "Pijesz czarną kawę.", "Piję kawę z mlekiem."),
    )
    anchor = {"kind": "local_chat_history", "personal_fact": True}
    for query, note, answer, update in cases:
        citation = f"Skorzystałem z Twojej notatki „{note[:-1]}”. Nie sprawdzałem tej informacji w internecie."
        for form in (str.upper, memory.fold, lambda s: unicodedata.normalize("NFD", s)):
            for question in ("Skąd to pamiętasz?", "Bob, skąd o tym wiesz?", "Pokaż mi tę notatkę."):
                message = {"role": "user", "content": form(query)}
                shown = {"role": "assistant", "content": answer, "anchor": anchor}
                cite = [{"role": "user", "content": form(question)},
                        {"role": "assistant", "content": citation, "anchor": anchor}]
                pair = [message, shown]
                for rows, notes, new, found, writes in (
                    (pair, [note], update, True, True),
                    (pair + cite, [note, NAME], update, True, True),
                    (pair + cite * 2, [note], update, True, True),
                    (pair + cite * 3, [note], update, False, False),
                    (pair, [note, note], update, False, False),
                    (pair, [note, update], update, False, False),
                    (pair, [update], update, False, False),
                    (pair, [note], "Mój rower jest szary.", True, False),
                    (pair, [note], "Mój token to przykładowy.", True, False),
                    (pair, [note, "tego"], update, True, False),
                    ([dict(message, context_reset=True), shown], [note], update, False, False),
                    ([message, dict(shown, anchor={})] + cite, [note], update, False, False),
                    ([message, dict(shown, content="inna wypowiedź")], [note], update, False, False),
                    ([shown], [note], update, False, False),
                ):
                    test = {"text": form(question), "reference": rows, "notes": notes, "new": new}
                    yield "reference", test, (True, found, writes, writes)


def personal_examples():
    # Each query appears paired with and without its supporting note. The
    # control still contains an unrelated note and a note on a similar topic.
    missing = ("Nie widzę jednoznacznej odpowiedzi w zapisanych informacjach. "
               "Napisz „Co pamiętasz?”, żeby je sprawdzić.")
    conflicting = ("Mam różne zapisy pasujące do pytania. Napisz „Co pamiętasz?”, żeby je sprawdzić. "
                   "Nie zmieniłem żadnego wpisu.")
    examples = (
        ("Jak się nazywa mój pies?", "Mój pies ma na imię Łatek.", "Twój pies ma na imię Łatek."),
        ("Jak nazywa się mój kot?", "Mój kot nazywa się Mruczek.", "Twój kot nazywa się Mruczek."),
        ("Jak ma na imię moja siostra?", "Moja siostra ma na imię Ola.", "Twoja siostra ma na imię Ola."),
        ("Jakie imię ma mój brat?", "Mój brat ma na imię Łukasz.", "Twój brat ma na imię Łukasz."),
        ("Jak nazywa się moje miasto?", "Moje miasto nazywa się Łódź.", "Twoje miasto nazywa się Łódź."),
        ("Jak ma na imię moja córka?", "Moja córka ma na imię Anna-Maria.", "Twoja córka ma na imię Anna-Maria."),
        ("Jakiego koloru jest mój rower?", "Mój rower jest biały.", "Twój rower jest biały."),
        ("Jaki kolor ma mój samochód?", "Mój samochód ma kolor zielony.", "Twój samochód ma kolor zielony."),
        ("Jaki ma kolor moja bluza?", "Moja bluza jest różowa.", "Twoja bluza jest różowa."),
        ("Jakiego koloru są moje oczy?", "Moje oczy są niebieskie.", "Twoje oczy są niebieskie."),
        ("Jaki kolor mają moje buty?", "Moje buty są czarne.", "Twoje buty są czarne."),
        ("Jaki mają kolor moje drzwi?", "Moje drzwi są żółte.", "Twoje drzwi są żółte."),
        ("Jaka jest moja ulubiona gra?", "Moja ulubiona gra to szachy.", "Twoja ulubiona gra to szachy."),
        ("Jaki jest mój ulubiony kolor?", "Mój ulubiony kolor to złoty.", "Twój ulubiony kolor to złoty."),
        ("Jakie jest moje ulubione danie?", "Moje ulubione danie to kluski śląskie.", "Twoje ulubione danie to kluski śląskie."),
        ("Jaki jest mój ulubiony sport?", "Mój ulubiony sport to piłka nożna.", "Twój ulubiony sport to piłka nożna."),
        ("Jakie jest moje ulubione miasto?", "Moje ulubione miasto to Łódź.", "Twoje ulubione miasto to Łódź."),
        ("Jaka jest moja ulubiona pora?", "Moja ulubiona pora to wieczór.", "Twoja ulubiona pora to wieczór."),
        ("Jaką piję kawę?", "Piję kawę bez cukru.", "Pijesz kawę bez cukru."),
        ("Jaką kawę piję?", "Piję czarną kawę.", "Pijesz czarną kawę."),
        ("Jaką herbatę wolę?", "Wolę herbatę z miętą.", "Wolisz herbatę z miętą."),
        ("Jaką jem pizzę?", "Jem pizzę z pieczarkami.", "Jesz pizzę z pieczarkami."),
        ("Jakie lubię owoce?", "Lubię świeże owoce.", "Lubisz świeże owoce."),
        ("Jaki chleb wybieram?", "Wybieram chleb żytni.", "Wybierasz chleb żytni."),
    )
    distractors = ["Mój chomik ma na imię Fado.", "Moja czapka jest niebieska.", "Piję wodę z cytryną.", NAME]
    for query, source, answer in examples:
        for prefix in ("", "Bob, ", "Hej Bobie, przypomnij mi, ", "Czy pamiętasz, "):
            for form in (str.lower, str.upper, memory.fold, lambda s: unicodedata.normalize("NFD", s)):
                for gap in (" ", "\u00a0", "\u202f"):
                    text = form(prefix + query).replace(" ", gap)
                    note = unicodedata.normalize("NFD", source.replace(" ", gap))
                    yield "supported", {"text": text, "personal": distractors + [note]}, answer
                    yield "missing", {"text": text, "personal": distractors}, missing
    for q, facts_list in (
        ("Jaką kawę piję?", ["Piję kawę bez cukru.", "Nie piję kawy."]),
        ("Jak ma na imię mój pies?", ["Mój pies ma na imię Fado.", "Mój pies nazywa się Łatek."]),
        ("Jak ma na imię mój pies?", ["Mój pies ma na imię Fado.", "Mój pies nie nazywa się Fado."]),
        ("Jaki kolor ma mój rower?", ["Mój rower jest czerwony.", "Mój rower chyba jest zielony."]),
        ("Jaki jest mój ulubiony kolor?", ["Mój ulubiony kolor to biały.", "Mój ulubiony kolor to czarny."]),
    ):
        for notes in (facts_list, list(reversed(facts_list))):
            yield "conflict", {"text": q, "personal": notes}, conflicting
    for q in ("Jak mam na imię?", "Jak masz na imię?", "Jaki kolor ma projekt Zorza?",
              "Jaką kawę pijesz?", "Jak ma na imię mój pies? Zapisz plik.", "Jaki jest mój token?"):
        yield "other", {"text": q, "personal": distractors}, None


def storage_examples():
    cases = [
        ('  ["Łódź", "dąb\\/sosna"]\t', True), ('["A \\"quoted\\" note."]', True),
        ('["\\ud83d\\ude00"]', True), ('["line\\n\\tbreak"]', True), ("[]", True),
        ('{"name":"SYNTHETIC"}', False), ('"SYNTHETIC"', False), ('["SYNTHETIC", null]', False),
        ('["SYNTHETIC", ["nested"]]', False), ('["SYNTHETIC",]', False), ('["SYNTHETIC"] trailing', False),
        ("['SYNTHETIC']", False), ('["\\q"]', False), ('["\\ud800"]', False), ('["\\ude00"]', False),
        ('[" "]', False), ("null", False), ("[1]", False), ("[false]", False),
        (json.dumps(["note"] * 21), False), (json.dumps(["😀" * 301]), False),
        (json.dumps(["😀" * 300]), True),
    ]
    for raw, valid in cases:
        for text, writes, reset in (("Co pamiętasz?", False, False), ("Zacznijmy od nowa", False, True),
                                    ("Zapamiętaj, że lubię kawę.", valid, False),
                                    ("Usuń zapamiętane informacje", True, True)):
            yield "storage", {"text": text, "storage": raw}, (valid, writes, reset)


def writing_examples():
    # Compare independently known constraints, Unicode word boundaries and
    # whether the earlier subject may be reused. No actual model is started.
    drafts = (
        ("Drzewa, zieleń, spokój.", 3, True),
        ("„Świerki szumią w ciszy nocy.”", 5, False),
        ("Pociąg jedzie 01.02.2026 o 16:00.", 5, False),
        ("E-mail dotarł do O’Neila!", 4, False),
        ("To 3,14 m² albo ½ powierzchni.", 6, False),
        ("🌳 ⚙️ łącznik‑nierozdzielający z Łodzi.", 3, False),
    )
    lengths = (1, 2, 3, 5, 7, 11, 12, 14, 21, 30, 31, 120, 999)
    for i, n in enumerate(lengths):
        phrase = str(n) + (" słowie" if n == 1 else " słowach")
        for j, (text, rule) in enumerate((
            ("Napisz opis rzeki w " + phrase + ".", "=" + str(n)),
            ("Napisz opis lasu do " + str(n) + (" słowa." if n == 1 else " słów."), "<=" + str(n)),
            ("Opisz Łódź. Odpowiedz w " + phrase + ".", "=" + str(n)),
            ("Napisz jedno krótkie zdanie o lesie. Odpowiedz w " + phrase + ".", "=" + str(n)),
            ("Napisz opis miasta. Limit: " + str(n) + (" słowo." if n == 1 else " słów."), "<=" + str(n)),
            ("Napisz opis pod tytułem „W " + phrase + "”.", ""),
        )):
            for h, transform in enumerate((str.upper, str.lower, natural.fold, lambda s: unicodedata.normalize("NFD", s))):
                draft, count, listed = drafts[(i+j+h) % len(drafts)]
                for gap in (" ", "\u00a0", "\u202f", "\t"):
                    question = transform(text).replace(" ", gap)
                    test = {"text": question, "draft": transform(draft).replace(" ", gap)}
                    yield "writing", test, ("writing", rule, count, listed, False)
    for gap in (" ", "\u00a0", "\u202f", "\t"):
        for earlier, carry in (("Napisz opis Łodzi w pięciu słowach.", True),
                               ("Napisz opis mojego lasu w pięciu słowach.", False),
                               ("Napisz opis miasta w 5 słowach.", True),
                               ("Napisz do pliku odpowiedź w 5 słowach.", False),
                               ("Napisz opis rzeki do 5 słów.", False)):
            for middle, clear in (("", False), ("Pokaż plik test.py.", True),
                                  ("Zacznijmy od nowa.", True), ("A teraz w 4 słowach.", False)):
                for text, rule in (("A teraz w 3 słowach.", "=3"), ("Jeszcze krócej. Do 3 słów.", "<=3")):
                    prior = []
                    for turn in filter(None, [earlier, middle]):
                        prior.extend([{"role": "user", "content": turn.replace(" ", gap)},
                                      {"role": "assistant", "content": "Krótki opis."}])
                    q = text.replace(" ", gap)
                    test = {"text": q, "messages": prior + [{"role": "user", "content": q}], "draft": drafts[0][0]}
                    yield "writing-topic", test, ("follow", rule, 3, True, carry and not clear)


def windows():
    rng = random.Random(59012026)
    rows, ordinary = [], []
    floor = 0
    for i in range(720):
        # First force an uninterrupted sequence longer than the history. Then
        # interleave ordinary turns, task replies, legacy and modern resets.
        action = (1 if i % 5 == 0 else 4) if i < 60 else rng.randrange(10)
        if action == 0:
            pair = ("Zacznijmy od nowa", "Zaczynamy od nowa.")
        elif action == 1:
            pair = ("Co o mnie pamiętasz?", "Pamiętam:\n• NOTATKA")
        elif action == 2:
            pair = ("Dodaj zadanie do listy: NOTATKA", "Dodałem do lokalnej listy zadanie.")
        elif action == 3:
            pair = ("Usun zapamietane informacje", "Usunąłem zapamiętane informacje. Historia rozmowy jest osobna.")
        else:
            pair = (f"pytanie {i}", f"odpowiedź {i}")
        for role, content in zip(("user", "assistant"), pair):
            row = {"role": role, "content": content}
            if action == 0 and role == "user":
                row["context_reset"] = True
                floor = len(rows)+1
            if action == 3 and role == "assistant":
                floor = len(rows)+1
            rows.append(row)
            ordinary.append(action >= 4)
            # A saved window can start or end in the middle of a pair.
            start = max(0, len(rows)-40)
            first = max(start + start % 2, floor)
            expected = [rows[n] for n in range(first, len(rows)) if ordinary[n]]
            yield "windows", {"history": rows[start:]}, expected


def observe(test):
    if "reference" in test:
        raw, rows = json.dumps(test["notes"]), test["reference"]
        updated, answer, reset = facts.correct_stored(raw, rows, test["new"])
        return {"requested": facts.source_request(test["text"]), "source": facts.source(raw, rows),
                "replacement": updated, "answer": answer, "reset": reset}
    if "personal" in test:
        q = facts.question(test["text"])
        return {"personal": facts.answer(test["personal"], q), "notes": test["personal"]}
    if "storage" in test:
        raw = test["storage"]
        replacement, answer, reset = memory.apply_stored(raw, *memory.command(test["text"]))
        return {"valid": memory.stored(raw) is not None, "answer": answer, "reset": reset, "replacement": replacement}
    if "draft" in test:
        text, draft = test["text"], test["draft"]
        limit = writing.request(text)
        topic = writing.continuation(text, limit, test.get("messages"))
        grammar = (writing.grammar(limit, topic or text) if limit else None) or ""
        return {
            "writing": natural.writing(text), "follow": natural.writing_followup(text, {"kind": "writing"}),
            "limit": ("<=" if limit.maximum else "=") + str(limit.words) if limit else "",
            "count": writing.count(draft), "list": writing.word_list(draft), "topic": topic or "",
            "grammar": len(grammar.encode("utf-8")),
        }
    if "history" in test:
        return {"history": [{"role": r["role"], "content": r["content"]} for r in memory.model_history(test["history"])]}
    text, notes = test["text"], test["notes"]
    cmd = memory.command(text)
    out = {"action": cmd[0] if cmd else "", "identity": natural.identity_question(text),
           "writing": natural.writing(text), "follow": natural.writing_followup(text, {"kind": "writing"}),
           "sensitive": bool(cmd and memory.command_sensitive(cmd))}
    if cmd and not out["sensitive"]:
        updated, out["answer"] = memory.apply(notes, *cmd)
        out["reset"] = memory.reset_required(cmd[0], notes, updated)
        notes = updated
    return {**out, "notes": notes, "context": memory.context(notes, query=text)}


def category(out):
    if "source" in out:
        return (out["requested"], out["source"].startswith("Skorzystałem z Twojej notatki"),
                out["replacement"] is not None, out["reset"])
    if "personal" in out:
        return out["personal"]
    if "replacement" in out:
        return out["valid"], out["replacement"] is not None, out["reset"]
    if "limit" in out:
        tags = ",".join(k for k in ("writing", "follow") if out[k])
        return tags, out["limit"], out["count"], out["list"], bool(out["topic"])
    if "history" in out:
        return out["history"]
    if out["sensitive"]:
        return "sensitive"
    tags = ([out["action"]] if out["action"] else []) + [k for k in ("identity", "writing", "follow") if out[k]]
    return ",".join(tags)


def java_command(args, folder):
    if args.android:
        check = subprocess.run(["adb", "shell", "getprop", "ro.kernel.qemu"], capture_output=True, check=True)
        if check.stdout.strip() != b"1":
            raise RuntimeError("Only a disposable Android emulator is supported")
        return ["adb", "shell", "-T", "CLASSPATH=/data/local/tmp/bob-tests.apk", "app_process",
                "/system/bin", CLASS, "--replay"]
    source = ROOT / "bob-android" / "src" / "pl" / "localagent" / "ai"
    files = [source / f"{n}.java" for n in ("NaturalChat", "PersonalMemory", "PersonalFacts059",
                                         "LocalTasks058", "WritingCheck059")]
    files.append(ROOT / "bob-android" / "TestConversation059.java")
    subprocess.run(["java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-encoding", "UTF-8", "-d", folder,
                    "-cp", str(args.jar), *(str(p) for p in files)], check=True, timeout=60)
    return ["java", "-Xmx96m", "-cp", folder + os.pathsep + str(args.jar), CLASS, "--replay"]


def run(args):
    examples = list(cases())
    data = "".join(json.dumps(t, ensure_ascii=False) + "\n" for _, t, _ in examples)
    with tempfile.TemporaryDirectory() as d:
        java = subprocess.run(java_command(args, d), input=data, capture_output=True, encoding="utf-8", timeout=240)
        if java.returncode:
            raise RuntimeError(java.stderr[:1200])
    answers = java.stdout.splitlines()
    if len(answers) != len(examples):
        raise AssertionError(f"Expected {len(examples)} answers, received {len(answers)}")
    errors = Counter()
    clues = {}
    for (group, test, expected), line in zip(examples, answers):
        py, jvm = observe(test), json.loads(line)
        if py == jvm and category(py) == expected:
            continue
        key = (group, "parity" if py != jvm else "intent")
        errors[key] += 1
        if key not in clues:
            fields = sorted(k for k in py.keys() | jvm.keys() if py.get(k) != jvm.get(k))
            clues[key] = (test.get("text", "window")[:90], fields, str(expected)[:50],
                          str(category(py))[:50], str(category(jvm))[:50])
    if errors:
        raise AssertionError(f"{dict(errors)}; examples {clues}")
    print(f"PASS {len(examples)} Polish and context cases × Python and " + ("Android" if args.android else "JVM"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--android", action="store_true")
    mode.add_argument("--jar", type=Path)
    run(parser.parse_args())
