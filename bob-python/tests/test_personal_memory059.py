import json
from pathlib import Path
import tempfile
import unittest

from agent import Memory, Workspace
import gui
import natural_chat
import personal_facts059 as facts
import personal_memory as memory


class NoModel:
    def complete(self, *args):
        raise AssertionError("This question must work offline")


class PersonalMemory(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.restart()

    def restart(self):
        if hasattr(self, "mem"):
            self.mem.db.close()
        self.mem = Memory(self.root / "test.sqlite")
        self.addCleanup(self.mem.db.close)
        self.state = gui.State(Workspace(self.root), self.mem, NoModel())
        self.chat = self.state.chat

    def send(self, question):
        return self.chat.send(question)["answer"]

    def put_raw(self, raw):
        with self.mem.db:
            self.mem.db.execute("INSERT OR REPLACE INTO chat_options(name, value) VALUES('personal_memory',?)", (raw,))

    def stored_raw(self):
        return self.mem.db.execute("SELECT value FROM chat_options WHERE name='personal_memory'").fetchone()[0]

    def test_storage_roundtrip_and_read_only_queries(self):
        notes = ['A "quoted" note.', "Łódź/Śląsk", "linia\nnr 2", "Mój pies ma na imię Łatek."]
        raw = json.dumps(notes, indent=3, ensure_ascii=True)
        self.put_raw(raw)
        for text in ("Co pamiętasz?", "Jak mam na imię?", "Znajdź w pamięci pies",
                     "Zapomnij, że brak tej notatki", "Zacznijmy od nowa"):
            self.send(text)
            self.assertEqual(self.stored_raw(), raw)
        self.assertEqual(self.chat.remembered(), notes)
        self.assertIn("Zapamiętałem", self.send("Zapamiętaj, że dodaję wpis."))
        self.restart()
        self.assertEqual(self.chat.remembered(), ["dodaję wpis."] + notes)
        maximum = ["😀" * memory.MAX_NOTE] * memory.MAX_NOTES
        self.put_raw(json.dumps(maximum, ensure_ascii=True))
        self.assertEqual(self.chat.remembered(), maximum)

    def test_exact_facts_roundtrip_follow_corrections_and_forget(self):
        examples = (
            ("mój pies ma na imię Łatek.", "Jak się nazywa mój pies?", "Twój pies ma na imię Łatek."),
            ("mój samochód ma kolor zielony.", "Jakiego koloru jest mój samochód?", "Twój samochód ma kolor zielony."),
            ("moja bluza jest żółta.", "Jaki kolor ma moja bluza?", "Twoja bluza jest żółta."),
            ("moje oczy są niebieskie.", "Jakiego koloru są moje oczy?", "Twoje oczy są niebieskie."),
            ("moja ulubiona gra to Gra planszowa.", "Jaka jest moja ulubiona gra?", "Twoja ulubiona gra to Gra planszowa."),
            ("wolę herbatę z miętą.", "Czy pamiętasz, jaką wolę herbatę?", "Wolisz herbatę z miętą."),
            ("piję kawę bez cukru.", "Jaką piję kawę?", "Pijesz kawę bez cukru."),
        )
        for note, _, _ in examples:
            self.assertIn("Zapamiętałem", self.send("Zapamiętaj, że " + note))
        before = self.stored_raw()
        self.restart()
        for _, query, expected in examples:
            self.assertEqual(self.send(query), expected)
            self.assertEqual(self.chat.last_anchor(), {"kind": "local_chat_history", "personal_fact": True})
            self.assertNotIn(expected, str(self.chat.history(context_only=True)))
            self.assertEqual(before, self.stored_raw())
        self.assertIn("Poprawiłem pamięć", self.send(
            "Zamiast piję kawę bez cukru, zapamiętaj, że piję kawę z mlekiem."))
        self.restart()
        self.assertEqual(self.send("Jaką kawę piję?"), "Pijesz kawę z mlekiem.")
        self.assertNotIn("bez cukru", str(self.chat.history(context_only=True)))
        self.assertIn("Usunąłem", self.send("Zapomnij, że piję kawę z mlekiem."))
        self.restart()
        self.assertIn("Nie widzę jednoznacznej odpowiedzi", self.send("Jaką kawę piję?"))
        self.assertNotIn("z mlekiem", str(self.chat.history(context_only=True)))
        self.assertEqual(self.send("Jak ma na imię mój pies?"), "Twój pies ma na imię Łatek.")
        self.send("Usuń zapamiętane informacje")
        self.assertIn("Nie widzę jednoznacznej odpowiedzi", self.send("Jak ma na imię mój pies?"))

    def test_no_guessing_from_partial_negated_or_conflicting_personal_facts(self):
        for query, note, conflicting in (
            ("Jaką kawę piję?", "piję kawę bez cukru.", "piję kawę z mlekiem."),
            ("Jaką kawę piję?", "piję czarną kawę.", "nie piję kawy."),
            ("Jak ma na imię mój pies?", "mój pies nazywa się Łatek.", "mój pies nie nazywa się Łatek."),
            ("Jakiego koloru jest mój rower?", "mój rower jest biały.", "mój rower chyba jest czerwony."),
            ("Jaki jest mój ulubiony kolor?", "mój ulubiony kolor to czerwony.", "mój ulubiony kolor to zielony."),
        ):
            for notes in ([note, conflicting], [conflicting, note]):
                self.put_raw(json.dumps(notes))
                self.assertIn("Mam różne zapisy", self.send(query))
                self.assertEqual(self.chat.remembered(), notes)
        for query, note in (
            ("Jaką kawę piję?", "piję kawę i herbatę."),
            ("Jaką kawę piję?", "piję kawę z"),
            ("Jaką kawę piję?", "nie piję kawy."),
            ("Jaki kolor ma mój samochód?", "mój samochód jest zepsuty."),
            ("Jak się nazywa mój pies?", "mój pies ma na imię token"),
            ("Jak się nazywa mój pies?", "mój pies ma na imię Łatek jeśli..."),
            ("Jaka jest moja ulubiona gra?", "moja ulubiona gra to https://example.invalid"),
            ("Jak się nazywa mój pies?", "mój kot ma na imię Łatek."),
        ):
            self.put_raw(json.dumps([note]))
            self.assertIn("Nie widzę jednoznacznej odpowiedzi", self.send(query))
            self.assertEqual(self.chat.remembered(), [note])
        for query in ("Jaki kolor ma projekt Zorza?", "Jak mam na imię?", "Jak masz na imię?",
                      "Jak nazywa się mój pies? Usuń plik.", "Jaką kawę pijesz?", "Pokaż plik",
                      "Jakiego koloru jest mój token?", "Jaki kolor ma mój dom" + " " * 200):
            self.assertIsNone(facts.question(query))

    def test_facts_when_storage_is_unreadable_or_duplicated(self):
        self.put_raw('["mój pies ma na imię Łatek.", 17]')
        self.assertEqual(self.send("Jak nazywa się mój pies?"), memory.STORAGE_ERROR)
        self.assertEqual(self.stored_raw(), '["mój pies ma na imię Łatek.", 17]')
        values = ["moj pies ma na imie Fado.", "mój pies nazywa się Fado.", "mój pies jest biały."]
        self.put_raw(json.dumps(values))
        self.assertEqual(self.send("Jak nazywa się mój pies?"), "Twój pies ma na imię Fado.")
        self.assertEqual(self.send("Jakiego koloru jest mój pies?"), "Twój pies jest biały.")
        self.assertEqual(self.chat.remembered(), values)

    def test_source_reference_and_same_subject_correction_after_restart(self):
        examples = (
            ("mój pies ma na imię Łatek.", "Jak się nazywa mój pies?", "mój pies nazywa się Bruno."),
            ("moja bluza jest żółta.", "Jaki kolor ma moja bluza?", "moja bluza jest biała."),
            ("moja ulubiona gra to Gra planszowa.", "Jaka jest moja ulubiona gra?", "moja ulubiona gra to Sudoku."),
            ("piję kawę bez cukru.", "Jaką piję kawę?", "piję kawę z mlekiem."),
        )
        for note, query, replacement in examples:
            self.put_raw(json.dumps([note, "Inna notatka."]))
            self.send(query)
            self.restart()
            before = self.stored_raw()
            source = self.send("Bob, skąd o tym wiesz?")
            self.assertIn("„" + note.removesuffix(".") + "”", source)
            self.assertNotIn("Inna notatka", source)
            self.assertNotIn(note, str(self.chat.last_anchor()))
            self.assertNotIn(source, str(self.chat.history(context_only=True)))
            self.assertEqual(self.send("Pokaz mi te notatke."), source)
            self.assertEqual(before, self.stored_raw())
            self.restart()
            self.assertIn("Poprawiłem pamięć", self.send("Zamiast tego, zapamiętaj, że " + replacement))
            self.assertEqual(self.chat.remembered(), [replacement, "Inna notatka."])
            self.assertNotIn(source, str(self.chat.history(context_only=True)))
            self.restart()
            self.assertEqual(self.send(query), facts.answer([replacement], facts.question(query)))
            self.assertIn("Poprawiłem pamięć", self.send("Zamiast tej informacji zapamiętaj, że " + note))
            self.assertEqual(self.chat.remembered(), [note, "Inna notatka."])
            self.chat.clear()

    def test_pronoun_never_edits_unrelated_ambiguous_stale_or_private_notes(self):
        note = "piję kawę bez cukru."
        query = "Jaką piję kawę?"
        command = "Zamiast tego zapamiętaj, że piję kawę z mlekiem."
        raw = json.dumps([note], indent=1)
        self.put_raw(raw)
        self.assertIn("Niczego nie zmieniłem", self.send(command))
        for unrelated in ("Co pamiętasz?", "Jak mam na imię?", "Zacznijmy od nowa", "Jaki kolor ma mój rower?"):
            self.send(query)
            self.send(unrelated)
            self.assertIn("Niczego nie zmieniłem", self.send(command))
            self.assertEqual(raw, self.stored_raw())
        for new in ("mój pies ma na imię Łatek.", "piję herbatę z mlekiem.", "lubię kawę z mlekiem.",
                    "piję kawę i herbatę.", "nie piję kawy.", "piję kawę bez"):
            self.send(query)
            self.assertIn("Niczego nie zmieniłem", self.send("Zamiast tej notatki zapamiętaj, że " + new))
            self.assertEqual(raw, self.stored_raw())
        self.send(query)
        self.assertIn("Nie zapisuję", self.send("Zamiast tego zapamiętaj, że token SYNTHETIC_ABC"))
        self.assertNotIn("SYNTHETIC_ABC", str(self.chat.history()))
        self.assertEqual(raw, self.stored_raw())
        for later in ([], [note, note], [note, "nie piję kawy."], ["piję czarną kawę."], [note, "tego"]):
            self.put_raw(raw)
            self.send(query)
            changed = json.dumps(later)
            self.put_raw(changed)
            if later != [note, "tego"]:
                self.assertIn("Nie mogę wskazać", self.send("Skąd to pamiętasz?"))
            self.assertIn("Niczego nie zmieniłem", self.send(command))
            self.assertEqual(changed, self.stored_raw())
        self.put_raw(raw)
        self.send(query)
        self.put_raw("broken")
        self.assertEqual(self.send("Skąd wiesz?"), memory.STORAGE_ERROR)
        self.assertEqual(self.send(command), memory.STORAGE_ERROR)
        self.assertEqual("broken", self.stored_raw())

    def test_requires_consistent_visible_rows_and_typed_local_evidence(self):
        raw = json.dumps(["piję kawę bez cukru."])
        self.put_raw(raw)
        for damaged in ("UPDATE chat_messages SET context_reset=1 WHERE role='user'",
                        "UPDATE chat_messages SET content='other' WHERE role='user'",
                        "UPDATE chat_messages SET content='other' WHERE role='assistant'",
                        "UPDATE chat_anchors SET detail='{}'",
                        "DELETE FROM chat_messages WHERE role='user'"):
            self.chat.clear()
            self.send("Jaką kawę piję?")
            self.send("Skąd wiesz?")
            with self.mem.db:
                self.mem.db.execute(damaged)
            self.assertIn("Niczego nie zmieniłem", self.send("Zamiast tego zapamiętaj, że piję kawę z mlekiem."))
            self.assertEqual(raw, self.stored_raw())
        for query in ("Skąd wiesz, że to działa?", "Pokaż notatki w pliku", "Pokaż wszystkie wpisy",
                      "Pokaż ten wpis i usuń go.", "Skąd wiesz, że to prawda?", None, " " * 200):
            self.assertFalse(facts.source_request(query))

    def test_malformed_storage_never_leaks_or_becomes_empty_on_read(self):
        for raw in ('["SYNTHETIC"] trailing', '{"SYNTHETIC":"hidden"}', '"SYNTHETIC"', '["SYNTHETIC", null]',
                    '["SYNTHETIC", 8]', '["SYNTHETIC", ["nested"]]', '["SYNTHETIC",]',
                    "['SYNTHETIC']", '["\\q"]', '["\\ud800"]', '["\\ude00"]', '[" "]',
                    "null", "{}" * 8000, "[" * 18000, " " * 80001 + "[]",
                    json.dumps(["😀" * 301]), json.dumps(["SYNTHETIC"] * 21), '["SYNTHETIC"]\x00extra',
                    b'["SYNTHETIC"]', None):
            self.put_raw(raw)
            self.assertEqual(self.chat.remembered(), [])
            for text in ("Co pamiętasz?", "Jak mam na imię?", "Zapamiętaj, że mam na imię Ewa.",
                         "Zapomnij, że lubię kawę.", "Usuń poufne wpisy z pamięci"):
                self.assertIn("Niczego nie zmieniłem.", self.send(text))
                self.assertEqual(self.stored_raw(), raw)
            self.assertIn("Zaczynamy od nowa.", self.send("Zmieńmy temat"))
            self.assertEqual(self.stored_raw(), raw)
        self.assertNotIn("SYNTHETIC", str(self.chat.history()))
        self.restart()
        self.assertIn("Niczego nie zmieniłem.", self.send("Co pamiętasz?"))
        self.assertIn("Usunąłem zapamiętane informacje", self.send("Usuń zapamiętane informacje"))
        self.assertEqual(self.stored_raw(), "[]")
        self.assertEqual(self.chat.history(context_only=True), [])
        self.assertIn("Zapamiętałem", self.send("Zapamiętaj, że mam na imię Ewa."))
        self.assertEqual(self.send("Jak mam na imię?"), "Masz na imię Ewa.")

    def test_explicit_name_is_separate_from_assistant(self):
        self.assertIn("Nie mam zapisanego", self.send("Bob, jak mam na imię?"))
        self.assertEqual(self.send("Bob, jak masz na imię?"), "Mam na imię Bob.")
        self.assertIn("Łukasz", self.send("Bob, zapamiętaj, że mam na imię Łukasz."))
        self.restart()
        self.assertEqual(self.send("Czy pamiętasz, jak się nazywam?"), "Masz na imię Łukasz.")
        self.assertEqual(self.send("Hej Bob, jakie jest twoje imię?"), "Mam na imię Bob.")
        self.assertIn("Mikołaj", self.send("Zamiast mam na imię Łukasz, zapamiętaj, że mam na imię Mikołaj."))
        self.assertEqual(self.send("Jakie jest moje imię?"), "Masz na imię Mikołaj.")
        self.assertNotIn("Łukasz", str(self.chat.history(context_only=True)))
        self.assertIn("Łukasz", str(self.chat.history()))
        self.send("Bob, proszę, zapomnij, że mam na imię Mikołaj.")
        self.restart()
        self.assertIn("Nie mam zapisanego", self.send("Jak mam na imię?"))
        self.assertNotIn("Mikołaj", str(self.chat.history(context_only=True)))
        self.assertNotIn("Łukasz", str(self.chat.history(context_only=True)))
        self.assertEqual(self.chat.remembered(), [])

    def test_ambiguous_names_and_explicit_edits(self):
        self.send("Czy możesz zapamiętać, że mam na imię Ola?")
        self.assertEqual(self.send("Jak się nazywam?"), "Masz na imię Ola.")
        self.send("Zapisz w pamięci: moje imię to Ewa")
        self.assertIn("różne imiona", self.send("Przypomnij mi moje imię"))
        self.send("Zapomnij, że mam na imię Ola.")
        self.assertEqual(self.send("Jak mam na imię?"), "Masz na imię Ewa.")
        self.send("Usuń zapamiętane informacje")
        self.assertEqual(self.chat.history(context_only=True), [])
        self.send("Zapamiętaj, że córka ma na imię Ewa")
        self.assertIn("Nie mam zapisanego", self.send("Jak mam na imię?"))

    def test_preserve_spelling_and_offsets(self):
        self.send("Zapamiętaj, że znak ﬀ to ligatura")
        self.send("Zamiast znak ﬀ to ligatura zapamiętaj, że znak ﬁ to też ligatura.")
        self.assertEqual(self.chat.remembered(), ["znak ﬁ to też ligatura."])
        self.assertNotIn("..", self.chat.history()[-1]["content"])
        self.assertEqual(memory.command("Wyszukaj w pamięci ﬂota?"), ("search", "ﬂota"))
        self.assertEqual(memory.command("Czy mógłbyś zapamiętać że mój projekt to Łódź?"),
                         ("save", "mój projekt to Łódź"))
        self.assertEqual(memory.command("Bob, zapamietaj: Test ⚙️"), ("save", "Test ⚙️"))
        for not_command in ("Zapamiętajcie", "Zapomnijmy o tym", "Nie zapamiętaj tego",
                            "Pytam czy możesz zapamiętać, że mam na imię Ola",
                            "Jak masz na imię?", "Moje imię to Ola"):
            self.assertIsNone(memory.command(not_command))
        self.assertFalse(natural_chat.identity_question("Jak mam na imię?"))

    def test_privacy_and_removal_of_existing_sensitive_notes(self):
        private = ["numer 00000000000", "api_key fixture", "ha\u200bsło przykład", "Bearer przykład"]
        for note in private:
            self.assertIn("Nie zapisuję", self.send("Bob, zapamiętaj, że " + note))
            self.assertNotIn(note, str(self.chat.history()))
        self.assertEqual(self.chat.remembered(), [])
        legacy = private + ["Lubię czarną kawę"]
        with self.mem.db:
            self.mem.db.execute("INSERT OR REPLACE INTO chat_options(name, value) VALUES('personal_memory',?)",
                                (json.dumps(legacy),))
        for output in (self.send("Co o mnie pamiętasz?"), self.send("Znajdź w pamięci numer"),
                       memory.context(legacy, query="numer")):
            for note in private:
                self.assertNotIn(note, output)
        self.assertIn("Usunąłem poufne wpisy", self.send("Usuń poufne wpisy z pamięci"))
        self.restart()
        self.assertEqual(self.chat.remembered(), ["Lubię czarną kawę"])
        self.assertEqual(self.chat.history(context_only=True), [])
