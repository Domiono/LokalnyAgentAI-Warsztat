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
