import json
from pathlib import Path
import tempfile
import unittest

from agent import Memory, Workspace
import gui
import natural_chat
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
