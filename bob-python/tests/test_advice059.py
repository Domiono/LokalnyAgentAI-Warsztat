import json
from pathlib import Path
import tempfile
import unittest

import advice059
from agent import Memory, Workspace
import gui
import learning_report056


class NoModel:
    def complete(self, *args):
        raise AssertionError("This operation must run without inference")


def add(memory, task="Materiał PBR brick", lesson="Sprawdzony lokalny generator: cztery mapy, rozdzielczość 256."):
    memory.add_verified(task, lesson, {"result": "success", "source": "Local material generator",
                                       "job_id": "opaque-private-id"})


class Advice(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "test.sqlite"
        self.restart()

    def restart(self):
        if hasattr(self, "memory"):
            self.memory.db.close()
        self.memory = Memory(self.path)
        self.addCleanup(self.memory.db.close)
        self.state = gui.State(Workspace(self.root), self.memory, NoModel())

    def send(self, question):
        return self.state.action("chat_send", {"text": question})["answer"]

    def test_persistent_mute_restore_and_duplicate(self):
        m = self.memory
        add(m)
        add(m)
        self.assertEqual(len(m.recall("Jak zrobić teksturę cegły?")), 1)
        answer = self.send("Co się sprawdziło przy generowaniu tekstur?")
        self.assertIn("1. Materiał PBR brick", answer)
        self.assertNotIn("2. Materiał", answer)
        self.assertNotIn("opaque-private-id", answer)
        self.assertIn("lokalny generator materiałów", answer)
        self.restart()
        answer = self.send("Skąd wiesz, że to działa?")
        self.assertIn("1 odrębne wykonanie", answer)
        self.assertIn("Nie uruchamiałem teraz testu.", answer)
        self.assertNotIn("opaque-private-id", answer)
        self.assertIn("Wyłączyłem", self.send("To rozwiązanie nie działa."))
        self.restart()
        m = self.memory
        add(m)
        self.assertFalse(m.recall("tekstury"))
        self.assertIn("Nie mam pasujących", self.send("Pokaż sprawdzone rozwiązania dla PBR"))
        self.assertIn("Nie mam pasujących", self.send("Pokaż doświadczenia związane z PBR"))
        self.assertIn("Odrzucone rozwiązania", self.send("Pokaż odrzucone rozwiązania"))
        self.assertIn("wyłączony z podpowiedzi", self.send("Jak to sprawdziłeś?"))
        self.assertIn("Przywróciłem", self.send("Przywróć rozwiązanie 1"))
        self.restart()
        self.assertEqual(len(self.memory.recall("pbr")), 1)
        self.assertIn("Materia", self.send("Pokaż sprawdzone rozwiązania"))
        self.assertNotIn("cztery mapy", json.dumps(self.state.chat.history(context_only=True), ensure_ascii=False))
        self.assertEqual(self.memory.db.execute("SELECT COUNT(*) FROM lessons").fetchone()[0], 3)

    def test_evidence_scope_run_count_and_no_metadata(self):
        secret = "local-private-id"
        def append(source, job, extra=None):
            self.memory.add_verified("Regresja projektu", "Zachowaj prawidłowy wynik.", {
                "source": source, "result": "success", "repo": secret + "/repo",
                "run_id": job, "job_id": job, "note": secret, **(extra or {})})
        append("Local material generator", secret)
        append("GitHub Actions", secret)
        append("GitHub Actions", secret)
        append("GitHub Actions", secret + "-2")
        append("GitHub Actions", [])
        self.send("Pokaż sprawdzone rozwiązania dla regresja")
        result = self.send("Ile razy sprawdziłeś rozwiązanie 1?")
        self.assertIn("2 odrębne wykonania", result)
        self.assertIn("Przebieg GitHub Actions", result)
        self.assertNotIn(secret, result)
        self.assertNotIn(secret, str(self.state.chat.last_anchor()))
        self.assertNotIn(secret, str(self.memory.recall("regresja")))
        for key, wanted in (("Windows Sandbox guest report (user confirmed)", "potwierdził raport z Windows Sandbox"),
                            ("GitHub Actions image report", "odbiór obrazu i kontrolę sumy pliku"),
                            ("nieznane " + secret, "Nie ustalę liczby odrębnych wykonań")):
            append(key, secret)
            self.send("Pokaż sprawdzone rozwiązania")
            answer = self.send("Pokaż potwierdzenie rozwiązania nr 1")
            self.assertIn(wanted, answer)
            self.assertNotIn(secret, answer)
        self.assertNotIn(secret, str(self.state.chat.history()))
        self.assertNotIn("Zachowaj", str(self.state.chat.history(context_only=True)))

    def test_evidence_never_switches_target_or_intercepts_unrelated_topic(self):
        for anchor in (None, {}, {"kind": "web"}, {"kind": "local_chat_history"},
                       {"kind": "project_read", "solutions059": []}):
            self.assertIsNone(advice059.request("Skąd wiesz, że to działa?", anchor))
        add(self.memory)
        add(self.memory, "Materiał PBR wood")
        self.send("Pokaż sprawdzone rozwiązania")
        self.assertIn("Które rozwiązanie", self.send("Co potwierdza test?"))
        self.assertIn("Które rozwiązanie", self.send("Pokaż dowód dla rozwiązania nr 3"))
        add(self.memory, "Materiał PBR asphalt")
        self.assertIn("2. Materiał PBR brick", self.send("Jak sprawdziłeś rozwiązanie 2?"))
        self.assertIn("Wyłączyłem", self.send("Odrzuć rozwiązanie 2"))
        self.assertIn("PBR wood", self.send("Pokaż sprawdzone rozwiązania"))
        self.memory.db.execute("DELETE FROM lessons WHERE task=?", ("Materiał PBR wood",))
        self.memory.db.commit()
        self.assertIn("nie jest już aktualna", self.send("Pokaż potwierdzenie rozwiązania 2"))
        self.assertIn("Niczego nie zmieniłem", self.send("Odrzuć rozwiązanie 1"))

    def test_choice_is_evidence_only_and_survives_restart(self):
        add(self.memory)
        add(self.memory, "Materiał PBR wood")
        self.send("Pokaż sprawdzone rozwiązania")
        original = self.state.chat.last_anchor()
        self.assertIsNone(advice059.request("2", original))
        self.assertIsNone(advice059.request("Drugie", original))
        self.assertIn("Podaj numer", self.send("Nie rozumiem."))
        prompt = self.state.chat.last_anchor()
        self.assertIs(prompt["proof_choice059"], True)
        for invalid in ("2 i 3", "2, przywróć", "Drugie i odrzuć je", "2.5", "2 kg", "1 + 1", "Pierwsze dwa"):
            self.assertIsNone(advice059.request(invalid, prompt))
        self.assertIsNone(advice059.request("2", {**prompt, "proof_choice059": "true"}))
        self.assertIsNone(advice059.request("2", {**prompt, "kind": "web"}))
        for question in ("2", "Numer 2", "Drugie", "Drugie rozwiązanie", "Mam na myśli drugie.", "Chodzi mi o nr 2."):
            self.assertEqual(advice059.request(question, prompt), ("proof", 2))
        self.restart()
        self.assertIn("Które rozwiązanie", self.send("Trzecie"))
        self.restart()
        # A newer record must not change the position on the displayed list.
        add(self.memory, "Materiał PBR concrete")
        self.assertIn("2. Materiał PBR brick", self.send("Chodzi mi o drugie."))
        proof = self.state.chat.last_anchor()
        self.assertEqual(proof["proof_position059"], 2)
        self.assertNotIn("proof_choice059", proof)
        self.assertIsNone(advice059.request("1", proof))
        self.restart()
        plain = self.send("Co to znaczy w praktyce?")
        self.assertIn("2. Materiał PBR brick", plain)
        self.assertIn("Generator utworzył materiał.", plain)
        self.assertNotIn("PBR wood", plain)
        self.assertIn("2. Materiał PBR brick", self.send("Ile razy to sprawdziłeś?"))
        self.assertEqual(len(self.memory.recall("PBR")), 3)
        self.assertEqual(self.memory.db.execute(
            "SELECT count(*) FROM chat_options WHERE name='muted_lessons059'").fetchone()[0], 0)
        self.send("Pokaż sprawdzone rozwiązania")
        self.assertIn("Podaj numer", self.send("Co potwierdza test?"))
        self.memory.db.execute("DELETE FROM lessons WHERE task=?", ("Materiał PBR wood",))
        self.memory.db.commit()
        self.assertIn("nie jest już aktualna", self.send("2"))
        self.assertIsNone(advice059.request("2", self.state.chat.last_anchor()))

    def test_explanation_does_not_restore_rejected_advice(self):
        add(self.memory)
        self.send("Pokaż sprawdzone rozwiązania")
        self.send("Odrzuć rozwiązanie 1")
        self.send("Pokaż odrzucone rozwiązania")
        self.assertIn("wyłączony z podpowiedzi", self.send("Nie rozumiem"))
        self.assertEqual(self.memory.recall("PBR"), [])

    def test_proof_cannot_switch_source_between_listing_and_explanation(self):
        task, lesson = "Regresja projektu", "Zachowaj prawidłowy wynik."
        add(self.memory, task, lesson)
        self.assertIn("lokalny generator", self.send("Pokaż sprawdzone rozwiązania"))
        self.memory.add_verified(task, lesson, {"result": "success", "source": "GitHub Actions", "run_id": "test-run"})
        self.assertIn("nie jest już aktualna", self.send("Skąd wiesz, że to działa?"))
        self.assertIn("zakończony test GitHub Actions", self.send("Pokaż sprawdzone rozwiązania"))
        self.assertIn("Potwierdzenie dotyczy tylko wykonanych kroków.", self.send("Nie rozumiem."))
        self.assertNotIn("test-run", str(self.state.chat.last_anchor()))

    def test_stale_mismatched_and_ambiguous_feedback(self):
        add(self.memory)
        add(self.memory, "Materiał PBR wood")
        self.assertIn("Niczego nie zmieniłem", self.send("Odrzuć rozwiązanie 1"))
        self.send("Pokaż sprawdzone rozwiązania")
        self.assertIn("Niczego nie zmieniłem", self.send("To rozwiązanie nie działa"))
        self.send("Pokaż sprawdzone rozwiązania")
        self.assertIn("Niczego nie zmieniłem", self.send("Przywróć rozwiązanie 1"))
        self.send("Pokaż sprawdzone rozwiązania")
        self.assertIn("Niczego nie zmieniłem", self.send("Odrzuć rozwiązanie 3"))
        self.send("Pokaż sprawdzone rozwiązania")
        self.send("Pokaż listę zadań")
        self.assertIn("Niczego nie zmieniłem", self.send("Odrzuć rozwiązanie 1"))
        self.send("Pokaż sprawdzone rozwiązania")
        self.memory.db.execute("DELETE FROM lessons WHERE task=?", ("Materiał PBR wood",))
        self.memory.db.commit()
        self.assertIn("Niczego nie zmieniłem", self.send("Odrzuć rozwiązanie 1"))
        self.assertEqual(len(self.memory.recall("PBR")), 1)

    def test_ranking_exact_words_and_privacy(self):
        m = self.memory
        add(m)
        add(m, "Materiał PBR wood")
        add(m, "Materiał PBR asphalt")
        add(m, "Materiał PBR concrete")
        add(m, "Materiał PBR wood", "dane contact@example.invalid")
        add(m, "Materiał PBR wood", "opis pod koniec " + "x"*512 + " Bearer test")
        m.add("Materiał PBR cegły", "ręczny wniosek")
        m.db.execute("INSERT INTO lessons(task,lesson,evidence) VALUES(?,?,?)",
                     ("Materiał PBR cegły", "nieudany test", '{"result":"failed"}'))
        m.db.execute("INSERT INTO lessons(task,lesson,evidence) VALUES(?,?,?)",
                     ("Materiał PBR cegły", "wadliwy wynik", '{'))
        m.db.commit()
        result = m.recall("Tekstura cegły")
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]["task"], "Materiał PBR brick")
        self.assertEqual(result[1]["task"], "Materiał PBR concrete")
        self.assertNotIn("opaque-private-id", str(result))
        self.assertNotIn("ręczny", str(result))
        self.assertFalse(m.recall("PR"))
        self.assertFalse(m.recall("PBRx"))
        self.assertFalse(m.recall("success"))
        self.assertFalse(m.recall("job_id"))
        self.assertFalse(m.recall("jak i dla"))
        self.assertIn("Nie mam pasujących", self.send("Pokaż sprawdzone rozwiązania dla PBR kosmos"))
        self.assertIn("PBR brick", self.send("Pokaż sprawdzone rozwiązania dla tekstury cegły"))
        self.assertNotIn("PBR wood", self.send("Pokaż sprawdzone rozwiązania dla tekstury cegły"))
        self.assertNotIn("example.invalid", self.send("Pokaż sprawdzone rozwiązania dla PBR"))
        self.assertNotIn("example.invalid", learning_report056.run(m, "pbr"))
        self.assertIn("Podaj krótki temat", self.send("Pokaż sprawdzone rozwiązania dla qa@example.invalid"))
        self.assertNotIn("example.invalid", str(self.state.chat.history()))

    def test_nonbreaking_spaces_do_not_revive_a_rejected_lesson(self):
        add(self.memory, "Zadanie PBR", "Poprawna próba.")
        self.send("Pokaż sprawdzone rozwiązania")
        self.assertIn("Wyłączyłem", self.send("Odrzuć rozwiązanie 1"))
        for mask in range(16):
            task = ("\u00a0" if mask & 1 else "") + "Zadanie PBR" + ("\u202f" if mask & 2 else "")
            lesson = ("\u202f" if mask & 4 else "") + "Poprawna próba." + ("\u00a0" if mask & 8 else "")
            add(self.memory, task, lesson)
        self.restart()
        self.assertEqual(self.memory.recall("PBR"), [])
        self.assertIn("Nie mam pasujących", self.send("Pokaż sprawdzone rozwiązania"))
        self.assertIn("Zadanie PBR", self.send("Pokaż odrzucone rozwiązania"))
        self.assertIn("Przywróciłem", self.send("Przywróć rozwiązanie 1"))
        self.assertEqual(len(self.memory.recall("PBR")), 1)

    def test_invisible_marks_never_split_sensitive_labels_or_addresses(self):
        examples = ("sekret", "klucz-api", "klucz_api", "ha\u200bsło", "to\u200cken",
                    "QA@exam\u200bple.invalid", "QA@exam\nple.invalid", "klucz\u202fAPI", "numer\u00a0karty")
        for marker in examples:
            private = marker + " QA_MARKER"
            self.assertEqual(learning_report056.safe(private), "[ukryty wpis]")
            self.assertEqual(learning_report056.safe("x" * 250 + " " + private), "[ukryty wpis]")
            add(self.memory, "Wynik testu", private)
            add(self.memory, private, "Wynik testu")
        self.assertEqual(self.memory.recall("testu"), [])
        self.assertIn("Nie mam pasujących", self.send("Pokaż sprawdzone rozwiązania"))
        self.assertNotIn("QA_MARKER", learning_report056.run(self.memory, ""))
        self.assertNotIn("QA_MARKER", str(self.state.chat.history()))
        self.assertEqual(learning_report056.safe("\u202f"), "[ukryty wpis]")
        self.assertEqual(learning_report056.safe("\u00a0Zażółć  gęślą"), "Zażółć gęślą")
        self.assertEqual(learning_report056.safe("x" * 179 + "🏁"), "x" * 179)
        self.assertEqual(learning_report056.safe("x" * 178 + "🏁"), "x" * 178 + "🏁")

    def test_reject_specific_mapping_not_position_in_new_data(self):
        m = self.memory
        add(m)
        add(m, "Materiał PBR wood")
        self.send("Pokaż sprawdzone rozwiązania")
        add(m, "Materiał PBR asphalt")
        self.assertIn("Wyłączyłem", self.send("Odrzuć rozwiązanie 2"))
        self.assertEqual([r["task"] for r in m.recall("PBR")], ["Materiał PBR asphalt", "Materiał PBR wood"])
        self.assertIn("brick", self.send("Pokaż odrzucone rozwiązania"))
        self.assertIn("Przywróciłem", self.send("Przywróć rozwiązanie nr 1"))
        self.assertEqual(len(m.recall("PBR")), 3)

    def test_bad_feedback_is_not_ignored(self):
        m = self.memory
        add(m)
        for raw in ('{', '{}', '["invalid"]', '[1]', '[] trailing', "x"*4100):
            m.db.execute("INSERT OR REPLACE INTO chat_options(name, value) VALUES(?, ?)",
                         (advice059._FEEDBACK, raw))
            m.db.commit()
            self.assertFalse(m.recall("PBR"))
            self.assertIn("Nie potwierdziłem", self.send("Pokaż sprawdzone rozwiązania"))

    def test_capacity_never_unmutes_old_lessons_without_an_explicit_current_choice(self):
        restore = "Przywróć starsze odrzucone rozwiązania"
        listing = "Pokaż odrzucone rozwiązania"
        for i in range(50):
            add(self.memory, f"Podpowiedź numer{i}")
            self.assertIn(f"1. Podpowiedź numer{i}", self.send("Pokaż sprawdzone rozwiązania"))
            self.assertIn("Wyłączyłem", self.send("Odrzuć rozwiązanie 1"))
        initial = advice059._muted(self.memory.db)
        self.assertEqual(len(initial), 50)
        add(self.memory, "Nowe zadanie")
        self.send("Pokaż sprawdzone rozwiązania")
        self.assertIn("Lista odrzuceń jest pełna.", self.send("Odrzuć rozwiązanie 1"))
        self.restart()
        self.assertEqual(advice059._muted(self.memory.db), initial)
        self.assertIn("Niczego nie zmieniłem", self.send(restore))
        self.assertIn("(1) nadal obowiązują", self.send(listing))
        # A different entry just fell out of the window. The count alone is
        # unchanged, but releasing that new set must require a fresh listing.
        add(self.memory, "Podpowiedź numer0")
        self.assertIn("Niczego nie zmieniłem", self.send(restore))
        self.assertFalse(self.memory.recall("numer0"))
        self.assertIn("numer0", self.send(listing + " dla numer0"))
        self.assertIn("Niczego nie zmieniłem", self.send(restore))
        self.assertEqual(advice059._muted(self.memory.db), initial)
        self.assertIn("Starsze blokady", self.send(listing))
        self.restart()
        self.assertIn("Usunąłem starsze blokady (1).", self.send(restore))
        self.assertIn("Niczego nie zmieniłem", self.send(restore))
        self.assertEqual(len(advice059._muted(self.memory.db)), 49)
        add(self.memory, "Podpowiedź numer1")
        self.assertEqual(self.memory.recall("numer1")[0]["task"], "Podpowiedź numer1")
        self.assertFalse(self.memory.recall("numer0"))
        self.assertIn("numer0", self.send(listing + " dla numer0"))
        self.assertIn("Przywróciłem", self.send("Przywróć rozwiązanie 1"))
        self.assertEqual(self.memory.recall("numer0")[0]["task"], "Podpowiedź numer0")

    def test_limits_and_cli(self):
        with tempfile.TemporaryDirectory() as d:
            m = Memory(Path(d)/"cli.sqlite")
            try:
                add(m)
                self.assertEqual(len(m.recall("PBR")), 1)
                for i in range(50):
                    add(m, "Test " + str(i), "Wynik testu")
                self.assertFalse(m.recall("PBR"))
                self.assertFalse(m.recall("test " * 2000))
                self.assertFalse(m.recall(None))
                self.assertEqual(len(m.recall("test")), 3)
            finally:
                m.db.close()
