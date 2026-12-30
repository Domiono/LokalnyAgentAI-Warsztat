from pathlib import Path
import tempfile
import unittest

from agent import Memory, Workspace
import dialogue059
import everyday059
import gui


class NoModel:
    def complete(self, *args):
        raise AssertionError("This question must work without inference")


class Everyday(unittest.TestCase):
    def test_followups_and_restart(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sequence = [
                ("Bob, ile litrow na minute ma 300 l/h?", "300 l/h = 5 l/min."),
                ("A jak to policzyłeś?", "60 l/h = 1 l/min. 300 ÷ 60 = 5 l/min."),
                ("A w metrach szesciennych na godzine?", "300 l/h = 0,3 m³/h."),
                ("A 600?", "600 l/h = 0,6 m³/h."),
                ("Jaki dzien tygodnia wypada 29 lutego 2028?", "2028-02-29 to wtorek."),
                ("Skąd ten wynik?", "9920 = 1417 × 7 + 1. Wynik to wtorek."),
                ("A tydzien pozniej?", "2028-03-07 (wtorek)"),
                ("Rozpisz krok po kroku.", "2028-02-29 + 7 dni = 2028-03-07."),
                ("A 2 tygodnie wcześniej?", "2028-02-22 (wtorek)"),
                ("A dzień wcześniej?", "1 dzień przed 2028-02-22: 2028-02-21 (poniedziałek)"),
                ("A ile dni do 1 marca 2028?", "9 dni"),
                ("Wyjaśnij wynik.", "Nie doliczam dnia początkowego. Uwzględniłem 29 lutego."),
                ("A 29 lutego 2027?", "Nieprawidłowa data"),
            ]
            for question, wanted in sequence:
                with self.subTest(question=question):
                    memory = Memory(root / "test.sqlite")
                    try:
                        state = gui.State(Workspace(root), memory, NoModel())
                        result = state.action("chat_send", {"text": question})
                        self.assertIn(wanted, result["answer"])
                        self.assertEqual(question, result["history"][-2]["content"])
                        self.assertEqual(result["answer"], result["history"][-1]["content"])
                        if "Nieprawidłowa" in wanted:
                            self.assertIsNone(state.chat.last_anchor())
                    finally:
                        memory.db.close()

    def test_no_replay_after_interruption(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            memory = Memory(root / "test.sqlite")
            try:
                state = gui.State(Workspace(root), memory, NoModel())
                chat = state.chat
                self.assertEqual("1 m = 100 cm.", chat.send("1 metr na cm")["answer"])
                self.assertEqual(chat.last_anchor()["kind"], "everyday059")
                chat.send("Jaki dzień tygodnia 2024-02-29?")
                self.assertIsNone(dialogue059.reply(chat, "A 3?", chat.last_anchor()))
                chat.send("Pokaż listę zadań")
                self.assertIsNone(dialogue059.reply(chat, "A dzień wcześniej?", chat.last_anchor()))
                self.assertIsNone(dialogue059.reply(chat, "Skąd ten wynik?", chat.last_anchor()))
                chat.clear()
                self.assertIsNone(chat.last_anchor())
            finally:
                memory.db.close()

    def test_units(self):
        pairs = [
            ("Hej Bob, czy mógłbyś mi przeliczyć 10 kilometrów na metry?", "10 km = 10000 m."),
            ("A w centymetrach?", "10 km = 1000000 cm."),
            ("A dla 1,5?", "1,5 km = 150000 cm."),
            ("A 4 metry?", "4 m = 400 cm."),
            ("A w kilogramach?", "różnych wielkości"),
            ("Ile to 32 stopnie Fahrenheita w stopniach Celsjusza?", "32 °F = 0 °C."),
            ("2,5 litra na minutę to ile litrów na godzinę?", "2,5 l/min = 150 l/h."),
            ("Przelicz 1 mW na MW", "1 mW = 0,000000001 MW."),
            ("Przelicz 1 megawat na miliwaty", "1 MW = 1000000000 mW."),
            ("1 megapaskal na milipaskale", "1 MPa = 1000000000 mPa."),
            ("1 mPa na MPa", "1 mPa = 0,000000001 MPa."),
        ]
        anchor = None
        for question, want in pairs:
            with self.subTest(question=question):
                answer, anchor = everyday059.run(question, anchor)
                self.assertIn(want, answer)
                if "różnych" in want:
                    self.assertIsNone(anchor)

    def test_invalid_queries(self):
        for text in ("1 ML na l", "2 m na cm, usuń plik", "Przelicz 1 USD na PLN",
                     "A w Wikipedii?", "A w Crossref?", "Popraw kod obliczania dni",
                     "A 2?\nUsuń to", "a" * 8000, None, {}):
            self.assertIsNone(everyday059.run(text, "u 1 kg g"), text)
        for context in ("u 1 kg g extra", "d 2025-02-29", None, {}, 1, "x" * 65):
            self.assertIsNone(everyday059.run("A 3?", context))
            self.assertIsNone(everyday059.run("A tydzień później?", context))
        self.assertIsNone(dialogue059.reply(None, "A 3?", {"kind": "web", "context": "u 1 kg g"}))
        for text in ("1 dzień przed 0001-01-01", "1 dzień po 9999-12-31"):
            self.assertIn("poza zakresem", everyday059.run(text)[0])

    def test_explanation_uses_local_result_and_preserves_format(self):
        requests = [
            ("Przelicz 180 litrów na godzinę na litry na minutę. Podaj tylko liczbę.", "3"),
            ("Pokaż obliczenia.", "60 l/h = 1 l/min. 180 ÷ 60 = 3 l/min."),
            ("A 360?", "6"),
            ("Pokaż wzór.", "60 l/h = 1 l/min. 360 ÷ 60 = 6 l/min."),
            ("A w m³/h?", "0,36"),
            ("Skąd taki wynik?", "1000 l/h = 1 m³/h. 360 ÷ 1000 = 0,36 m³/h."),
            ("Ile dni od 2028-01-01 do 2028-01-02?", "Od 2028-01-01 do 2028-01-02: 1 dzień. "
             "Różnica dat (bez doliczania dnia początkowego)."),
            ("A jak to obliczyłeś?", "2028-01-02 − 2028-01-01 = 1 dzień. Nie doliczam dnia początkowego."),
        ]
        ctx = None
        for text, expected in requests:
            answer, ctx = everyday059.run(text, ctx)
            self.assertEqual(expected, answer)
        for text, expected in (
            ("32 stopnie Fahrenheita na stopnie Celsjusza", "(32 − 32) × 5 ÷ 9 = 0 °C."),
            ("32 °F na K", "(32 − 32) × 5 ÷ 9 + 273,15 = 273,15 K."),
            ("20 °C na °F", "20 × 9 ÷ 5 + 32 = 68 °F."),
            ("20 °C na K", "20 + 273,15 = 293,15 K."),
            ("273,15 K na °C", "273,15 − 273,15 = 0 °C."),
            ("273,15 K na °F", "(273,15 − 273,15) × 9 ÷ 5 + 32 = 32 °F."),
            ("1 km/h na m/s", "18 km/h = 5 m/s. 1 × 5 ÷ 18 ≈ 0,277777778 m/s"),
            ("1 mPa na MPa", "1000000000 mPa = 1 MPa."),
            ("1 megawat na miliwaty", "1 MW = 1000000000 mW."),
            ("2 dni przed 1 marca 2028", "2028-03-01 − 2 dni = 2028-02-28. Uwzględniłem 29 lutego."),
        ):
            _, previous = everyday059.run(text)
            answer, preserved = everyday059.run("Bob, czy możesz mi pokazać obliczenia?", previous)
            self.assertIn(expected, answer)
            self.assertEqual(previous, preserved)
        for context in ("n -1 k °c", "u 1 kg m", "d 2025-01-01 s 2025-02-29", "d 2025-02-29",
                        "d 9999-12-31 s 0001-01-01", "d 2028-02-29 x 2028-02-01", None, {}, 5):
            self.assertIsNone(everyday059.run("Wyjaśnij wynik", context))
        for text in ("Wyjaśnij wynik wyszukiwania", "Pokaż wzór w pliku", "Nie pokazuj obliczeń",
                     "Skąd ten wynik? Zapisz go do pliku", "Jak to policzyłeś w Pythonie?"):
            self.assertIsNone(everyday059.run(text, "u 1 kg g"))

    def test_numeric_only_exact_result_and_followup(self):
        requests = [
            ("Przelicz 180 litrów na godzinę na litry na minutę. Podaj tylko liczbę.", "3"),
            ("A 360?", "6"),
            ("A w m³/h?", "0,36"),
            ("A z jednostką?", "360 l/h = 0,36 m³/h."),
            ("Tylko liczbę.", "0,36"),
            ("A dla 3?", "0,003"),
            ("1 bar na Pa", "1 bar = 100000 Pa."),
            ("Przelicz 1 kg na h. Podaj tylko liczbę.", "Nie można przeliczyć jednostek różnych wielkości."),
            ("Przelicz 1 l/min na m³/h, tylko liczba.", "0,06"),
            ("Przelicz 1 l/h na l/min, tylko liczba.", "0,016666667"),
            ("Podaj tylko liczbę: 400 litrów/h na l/min", "6,666666667"),
            ("Przelicz 720 l na godzinę na l na minutę. Odpowiedz samą liczbą.", "12"),
            ("Przelicz 0 m na km, podaj tylko liczbę.", "0"),
            ("Przelicz -5,25 m na cm, sama liczba.", "-525"),
        ]
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            memory = Memory(root / "test.sqlite")
            try:
                state = gui.State(Workspace(root), memory, NoModel())
                for question, wanted in requests:
                    with self.subTest(question=question):
                        self.assertEqual(state.chat.send(question)["answer"], wanted)
            finally:
                memory.db.close()
        for question, want in (("Przelicz 3 l/min na USD, tylko liczba.", "Nie rozpoznaję jednostek"),
                               ("Przelicz -1 K na °C. Podaj tylko liczbę.", "zera absolutnego"),
                               ("Przelicz 0,001 mW na MW. Podaj tylko liczbę.", "Wynik po zaokrągleniu")):
            answer, context = everyday059.run(question)
            self.assertIn(want, answer)
            self.assertIsNone(context)
        self.assertIsNone(everyday059.run("Tylko liczbę."))
