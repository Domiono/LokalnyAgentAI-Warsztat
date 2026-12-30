from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
import gui
import project_context059 as local

SOURCE = ("def dodaj(a, b):\n"
          "    return a + b\n"
          "# Przeglad trzeciego wiersza\n"
          "def pomnoz(x, y):\n"
          "    return x * y\n"
          "# Koniec przykladu\n")


class NoModel:
    def complete(self, *args):
        raise AssertionError("This question must work without inference")


class LocalFileHistory(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.target = self.root / "mathdemo.py"
        self.target.write_bytes(SOURCE.encode())
        self.restart()

    def restart(self):
        if hasattr(self, "memory"):
            self.memory.db.close()
        self.memory = Memory(self.root / "test.sqlite")
        self.addCleanup(self.memory.db.close)
        self.state = gui.State(Workspace(self.root), self.memory, NoModel())
        self.chat = self.state.chat

    def send(self, question):
        return self.chat.send(question)["answer"]

    def test_chat_sequence_independent_of_model_or_network(self):
        with patch("public_web.read_url", side_effect=AssertionError("network")), \
                patch("github_file058.run_detail", side_effect=AssertionError("remote")):
            for question, wanted in [
                ("Bob, czy mozesz pokazac mi wiersze od 1 do 2 w pliku mathdemo.py?", "2:     return a + b"),
                ("Co robi ten fragment?", "sumę wartości a i b"),
                ("Jakiego narzedzia uzyles?", "Użyłem lokalnego podglądu pliku."),
                ("A nastepne 3 wiersze?", "5:     return x * y"),
                ("Ktory to plik?", "mathdemo.py, wiersze 3–5 z 6."),
                ("Pokaz poprzednie 2 wiersze", "Odczyt wierszy 1–2"),
                ("A od 4 do 5?", "Odczyt wierszy 4–5"),
                ("Wyjasnij ten fragment kodu", "iloczyn wartości x i y"),
                ("Pokaz ostatnie 2 wiersze", "6: # Koniec przykladu"),
                ("Pokaz kolejne wiersze", "To już koniec odczytanego pliku."),
            ]:
                with self.subTest(question=question):
                    self.restart()
                    self.assertIn(wanted, self.send(question))
                    self.assertEqual(self.chat.last_anchor()["scope"], "local_text059")
                    self.assertNotIn("return", str(self.chat.last_anchor()))
            self.assertNotIn("return", str(self.chat.history(context_only=True)))
            self.assertEqual(self.target.read_bytes(), SOURCE.encode())
            self.assertFalse(self.state.w.pending)

    def test_changed_file_different_project_and_reset(self):
        self.send("Pokaż wiersze 1-2 w pliku mathdemo.py")
        self.target.write_bytes(SOURCE.replace("\n", "\r\n").encode())
        self.assertIn("Plik zmienił się", self.send("Pokaż kolejne wiersze"))
        self.assertNotIn("path", self.chat.last_anchor())
        self.assertIn("Najpierw odczytaj", self.send("Pokaż wiersz 3"))
        self.send("Pokaż plik mathdemo.py")
        other = self.root/"other"
        other.mkdir()
        (other/"mathdemo.py").write_text("unrelated")
        self.state.w = Workspace(other)
        with patch.object(self.state.w, "path", side_effect=AssertionError("wrong folder")):
            self.assertIn("Najpierw odczytaj", self.send("Pokaż wiersze 1–2"))
        self.state.w = Workspace(self.root)
        self.send("Pokaż plik mathdemo.py")
        self.send("Usuń zapamiętane informacje")
        self.assertIn("Najpierw odczytaj", self.send("Pokaż wiersz 3"))

    def test_wide_rows_do_not_skip(self):
        self.target.write_text("\n".join(f"# {i} " + "x"*300 for i in range(1,105)))
        self.send("Przeczytaj plik mathdemo.py")
        first = self.chat.last_anchor()
        self.assertLess(first["last"], 40)
        self.send("Pokaż kolejne wiersze")
        second = self.chat.last_anchor()
        self.assertEqual(second["first"], first["last"]+1)
        self.send("Pokaż poprzednie wiersze")
        again = self.chat.last_anchor()
        self.assertEqual(again["last"], second["first"]-1)
        self.send("Pokaż ostatnie 40 linii")
        self.assertEqual(self.chat.last_anchor()["last"], 104)

    def test_no_read_on_invalid_range_or_forged_context(self):
        self.send("Pokaż plik mathdemo.py")
        anchor = self.chat.last_anchor()
        with patch.object(self.state.w, "path", side_effect=AssertionError("unexpected read")):
            for q in ["Pokaż wiersze 2-1", "Pokaż linie 0–12", "Pokaż wiersze 1–41", "A następne 41 wierszy?"]:
                cmd = local.request(q, anchor)
                self.assertIn("do 40 wierszy", local.run(self.state.w, self.chat.project_key(), cmd, anchor)[0])
            for bad in [{"path": "../bad.py"}, {"project": "X"}, {"first": True}, {"width": 41},
                        {"revision": "bad"}, {"kind": "web"}, {"last": 999999}]:
                self.assertIn("Najpierw odczytaj",
                              local.run(self.state.w, self.chat.project_key(),
                                        ("range", None, 1, 1), {**anchor, **bad})[0])

    def test_literal_names_redaction_and_topic(self):
        path = self.root / "zażółć.py"
        path.write_text('api_key = "SyntheticOnly"\nreturn a + b\n', encoding="utf-8")
        answer = self.send("Pokaż wiersze od 1 do 2 w pliku „zażółć.py”.")
        self.assertIn("ukryto wiersz", answer)
        self.assertNotIn("SyntheticOnly", answer)
        self.assertIn("zażółć.py", self.send("Który to plik?"))
        self.assertIn("sumę wartości", self.send("Co robi ten kod?"))
        self.send("Przelicz 1 kg na g")
        self.assertIn("Najpierw odczytaj", self.send("Pokaż wiersz 2"))
        self.assertIsNone(local.request("Pokaż kolejne wiersze", {"kind": "project_read", "scope": "public_file058"}))
        self.assertIsNone(local.request("Zmień drugi wiersz", None))

    def test_unique_file_lookup_then_explicit_selection(self):
        self.send("Znajdź plik mathdemo.py")
        self.assertIn("return x * y", self.send("Pokaż wiersze 4-5 w tym pliku"))
        self.send("Znajdź plik missing.py")
        self.assertIn("Najpierw odczytaj", self.send("Pokaż znaleziony plik"))
