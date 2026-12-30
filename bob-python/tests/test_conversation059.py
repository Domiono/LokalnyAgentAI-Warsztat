from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
import dialogue059
import gui
import natural_chat
import personal_memory as memory
import research


class CaptureModel:
    def write_text(self, messages):
        self.messages = messages
        return "To próba zachowania kontekstu rozmowy."

    def complete(self, *args):
        raise AssertionError("Unexpected model invocation")


class Conversation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.model = CaptureModel()
        self.restart()

    def restart(self):
        if hasattr(self, "mem"):
            self.mem.db.close()
        self.mem = Memory(self.root / "db.sqlite")
        self.addCleanup(self.mem.db.close)
        self.state = gui.State(Workspace(self.root), self.mem, self.model)
        self.chat = self.state.chat

    def send(self, question):
        return self.chat.send(question)["answer"]

    def test_reset_after_restart(self):
        with patch("public_web.read_url", side_effect=AssertionError("network")), \
                patch("web_search.search", side_effect=AssertionError("search")):
            self.send("Zapamiętaj, że mam na imię Łukasz.")
            self.chat.add("user", "Dawne pytanie PRZED")
            web = {"kind": "web", "url": "https://example.invalid/", "excerpts": ["PRZED"]}
            self.chat.result("Dawna odpowiedź PRZED", anchor=web)
            self.send("Przelicz 180 litrów na godzinę na litry na minutę.")
            self.assertTrue(self.chat.recent_web_sources())
            self.assertEqual(self.chat.last_anchor()["kind"], "everyday059")
            self.assertIn("Zaczynamy od nowa.", self.send("Witaj, Bob, proszę, zmieńmy temat."))
            self.restart()
            self.assertEqual(self.chat.recent_web_sources(), [])
            self.assertEqual(self.chat.saved_web_sources(), [])
            self.assertIsNone(self.chat.last_anchor())
            self.assertIsNone(dialogue059.reply(self.chat, "A 360?", self.chat.last_anchor()))
            self.assertEqual(self.chat.history(context_only=True), [])
            self.assertIn("PRZED", str(self.chat.history()))
            self.assertEqual("Masz na imię Łukasz.", self.send("Jak się nazyawm?"))
            self.chat.add("user", "Napisz opis lasu w pięciu słowach.")
            self.chat.conversation(writing=True)
            sent = str(self.model.messages)
            self.assertNotIn("PRZED", sent)
            self.assertNotIn("litrów", sent)
            self.assertNotIn("nazyawm", sent)
            self.assertIn("Łukasz", sent)
            self.assertIn("opis lasu", sent)
            self.assertFalse(self.state.w.pending)

    def test_forget_separates_history_and_model(self):
        self.send("Zapamiętaj, że lubię kawę z mlekiem.")
        self.chat.add("user", "Przed zapomnieniem lubię kawę z mlekiem.")
        self.chat.add("assistant", "Tak, kawę z mlekiem.")
        self.send("Zapomnij, że lubię kawę z mlekiem.")
        self.restart()
        self.chat.add("user", "Napisz opis lasu.")
        self.chat.conversation(writing=True)
        self.assertIn("mlekiem", str(self.chat.history()))
        self.assertNotIn("mlekiem", str(self.model.messages))
        self.assertEqual([], self.chat.remembered())

    def test_user_questions_and_typo_guard(self):
        self.send("Bob, zapamiętaj, że mam na imię Łukasz.")
        for text in ("Jak mam na imei?", "Przypomnisz mi, jak mam na imię?",
                     "Hej Bob, a jak ja mam na imie?", "Wiesz, jak się nazywam?",
                     "Jak\u00a0mam\u202fna\u00a0imię?", "JAK  SIĘ   NAZYWAM?"):
            with self.subTest(text=text):
                self.assertEqual("Masz na imię Łukasz.", self.send(text))
        for text in ("Co o mnie pameitasz?", "Co już o mnie pamiętasz?",
                     "Co pamiętasz o mnie?", "Pokaż moją paimeć"):
            self.assertIn("mam na imię Łukasz", self.send(text))
        self.assertTrue(natural_chat.identity_question("Witaj, Bob, proszę, jak masz na imię?"))
        for text in ("Usnu zapamiętane informacje", "Zapomnji, że mam na imię Łukasz.",
                     "Zapaimętaj, że mam na imię Adam", "Zacznijmy od nowa zadanie 2",
                     "Zmieńmy temat, co to jest fotosynteza?", "Nie zmieniajmy tematu",
                     "Co pamiętasz o projekcie?", "Podaj przykład: jak mam na imię?",
                     "A jak masz na imię?", "Może zresetujemy kontekst jutro?"):
            self.assertIsNone(memory.command(text), text)
        self.assertEqual(research.query("Zmieńmy temat, co to jest fotosynteza?"), "fotosynteza")

    def test_unicode_limits_syntax_and_value(self):
        value = "mój\u00a0projekt  nazywa się Próba"
        self.assertEqual(memory.command("Bob,\u00a0zapisz\u202fw  pamięci: " + value), ("save", value))
        self.assertIn("Zapamiętałem", self.send("Zapamiętaj, że " + "😀" * 300))
        self.assertIn("maksymalnie 300", self.send("Zapamiętaj, że " + "😀" * 301))
        self.assertIn("Nie zapisuję", self.send("Zapamiętaj, że klucz\u00a0  API PRÓBA"))
        self.assertNotIn("PRÓBA", str(self.chat.history()))
        self.assertNotIn("PRÓBA", str(self.chat.remembered()))
        self.assertFalse(memory.context(["😀" * 300], limit=602))
        self.assertIn("😀", memory.context(["😀" * 300], limit=603))

    def test_noop_does_not_claim_reset(self):
        self.send("Zapamiętaj, że mam na imię Łukasz.")
        self.chat.add("user", "Wcześniejsza wiadomość")
        self.chat.add("assistant", "Wcześniejsza odpowiedź")
        self.assertIn("już aktualna", self.send("Zamiast mam na imię Łukasz, zapamiętaj, że mam na imię Łukasz."))
        self.restart()
        self.assertIn("Wcześniejsza", str(self.chat.history(context_only=True)))

    def test_orphaned_assistant_never_starts_model_history(self):
        self.send("Zapamiętaj, że lubię czytać.")
        for i in range(19):
            self.chat.add("user", f"pytanie {i}")
            self.chat.add("assistant", f"odpowiedź {i}")
        self.chat.add("user", "pytanie po rotacji")
        self.restart()
        self.assertEqual(len(self.chat.history()), 40)
        self.assertIn("Zapamiętałem", self.chat.history()[0]["content"])
        self.assertEqual("pytanie 0", self.chat.history(context_only=True)[0]["content"])
        self.assertNotIn("Zapamiętałem", str(self.chat.history(context_only=True)))
