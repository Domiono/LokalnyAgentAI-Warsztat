from datetime import date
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
    def test_fill_only_the_missing_conversion_field(self):
        examples = (
            ("Przelicz 180 litrów na godzinę. Podaj tylko liczbę.", "Na jaką jednostkę przeliczyć 180 l/h?"),
            ("Nie rozumiem.", "Podaj jednostkę docelową, np. „na l/min”."),
            ("W kilogramach.", "Nie można przeliczyć jednostek różnych wielkości. Na jaką jednostkę"),
            ("Na litry na minutę.", "3"),
            ("A 360?", "6"),
            ("Nie rozumiem wyniku.", "60 l/h = 1 l/min. 360 ÷ 60 = 6 l/min."),
            ("Przelicz kilometry na godzinę", "Jaką wartość w km/h"),
            ("90 na m/s", "90 km/h = 25 m/s."),
            ("Przelicz 10 m na sekundę", "Na jaką jednostkę przeliczyć 10 m/s?"),
            ("Na km na godzinę", "10 m/s = 36 km/h."),
            ("Przelicz metry na centymetry.", "Jaką wartość w m mam przeliczyć na cm?"),
            ("2 kg", "To nie pasuje do wcześniejszych danych."),
            ("2,5 metra", "2,5 m = 250 cm."),
            ("Przelicz 180.", "Z jakiej jednostki i na jaką przeliczyć 180?"),
            ("Wynik w l/min", "W jakiej jednostce jest 180?"),
            ("W litrach na godzinę", "180 l/h = 3 l/min."),
            ("Ile kilometrów to 3500?", "W jakiej jednostce jest 3500?"),
            ("W metrach", "3500 m = 3,5 km."),
            ("Przelicz na hektary", "Co mam przeliczyć na ha?"),
            ("20000 metrów kwadratowych", "20000 m² = 2 ha."),
        )
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for text, phrase in examples:
                # Restart between each turn, so only persisted anchors can work.
                memory = Memory(root / "test.sqlite")
                try:
                    chat = gui.State(Workspace(root), memory, NoModel()).chat
                    result = chat.send(text)["answer"]
                    if phrase in ("3", "6"):
                        self.assertEqual(result, phrase)
                    else:
                        self.assertIn(phrase, result)
                    self.assertEqual(chat.last_anchor()["kind"], "everyday059")
                finally:
                    memory.db.close()

    def test_clarification_does_not_execute_or_guess(self):
        for text in ("Przelicz 180 litrów na godzinę", "Ile to 180 litrów na godzinę?",
                     "Zamień 180 litrów na godzinę", "180 litrów na godzinę", "Przelicz 180 l/h na"):
            self.assertEqual(everyday059.run(text), ("Na jaką jednostkę przeliczyć 180 l/h?", "c u 180 l/h ?"))
        prompt = "c n 180 l/h ?"
        for query in ("W Wikipedii?", "Na GitHubie", "Na litry na minutę i zapisz", "Zmień to w pliku",
                      "W metrach, uruchom", "2 albo 4", "https://example.invalid/", "Cofnij"):
            self.assertIsNone(everyday059.run(query, prompt))
        for forged in ("c n ? ? ?", "c x 2 m ?", "c u ? kg h", "c u 180 m cm", "c n ? ? USD",
                       "c n 1.2.3 ? l", "c u ? m cm execute", "c n 180 l/h ? extra", "c n ? kg " + "g"*100):
            self.assertIsNone(everyday059.run("1,5", forged))
        self.assertIsNone(everyday059.run("Na litry na minutę."))
        self.assertIsNone(everyday059.run("Nie rozumiem."))
        self.assertEqual(everyday059.run("A z jednostką?", prompt)[1], "c u 180 l/h ?")
        self.assertEqual(everyday059.run("Tylko liczbę", "c u 180 l/h ?")[1], prompt)
        self.assertEqual(everyday059.run("Na l/min", prompt), ("3", "n 180 l/h l/min"))
        self.assertEqual(everyday059.run("Przelicz w cm")[1], "c u ? ? cm")
        self.assertEqual(everyday059.run("1 metr", "c u ? ? cm")[0], "1 m = 100 cm.")
        self.assertEqual(everyday059.run("Przelicz metry na kilogramy"),
                         ("Nie można przeliczyć jednostek różnych wielkości.", None))
        self.assertIsNone(dialogue059.reply(None, "Na l/min", {"kind": "web", "context": prompt}))

    def test_device_date_and_previous_tool_date_have_distinct_meaning(self):
        fixed = date(2028, 2, 28)
        run = lambda text, context=None: everyday059.run(text, context, today=fixed)
        self.assertEqual(run("Jaką mamy dziś datę?"), (
            "Według zegara urządzenia dziś jest 2028-02-28 (poniedziałek).", "d 2028-02-28"))
        answer, previous = run("Jaki dzień będzie jutro?")
        self.assertIn("Jutro — 2028-02-29 (wtorek).", answer)
        self.assertEqual(previous, "d 2028-02-29 s 2028-02-28")
        # A question about the prior result keeps its original dates across
        # midnight. An explicit reference to tomorrow reads the new clock.
        following = date(2028, 3, 5)
        explained, context = everyday059.run("Jak to policzyłeś?", previous, today=following)
        self.assertIn("2028-02-28 + 1 dzień = 2028-02-29.", explained)
        self.assertEqual(context, previous)
        self.assertIn("2028-03-01", everyday059.run("A dzień później?", context, today=following)[0])
        self.assertIn("2028-03-06", everyday059.run("A jutro?", context, today=following)[0])
        for text, expected in (("Jaki był wczoraj dzień?", "2028-02-27"),
                               ("Jaka będzie data za dwa tygodnie?", "2028-03-13"),
                               ("Jaki dzień był tydzień temu?", "2028-02-21"),
                               ("Ile dni od 27 lutego 2028 do dziś?", "1 dzień."),
                               ("Ile dni do 2028-03-01?", "2 dni."),
                               ("Ile dni do 2028-02-28?", "0 dni.")):
            self.assertIn(expected, run(text)[0])
        for text in ("A jutro?", "A wczoraj miałem problem", "Jaka data za dni?", "Ile dni do wakacji?",
                     "Jaki dzień tygodnia był jutro?", "Jaka będzie data wczoraj?", "Jaka data w pliku?"):
            self.assertIsNone(run(text), text)
        self.assertIsNone(run("A jutro?", "u 1 kg g"))

    def test_year_clarification_is_bounded_and_never_guessed(self):
        fixed = date(2028, 2, 28)
        question, ctx = everyday059.run("Ile dni zostało do 29 lutego?", today=fixed)
        self.assertIn("Podaj też rok", question)
        self.assertEqual(ctx, "y do 29.2")
        self.assertEqual(everyday059.run("W 2027 roku.", ctx, today=fixed), ("Nieprawidłowa data kalendarzowa.", None))
        answer, computed = everyday059.run("Chodzi o 2028.", ctx, today=fixed)
        self.assertIn("do 2028-02-29: 1 dzień.", answer)
        self.assertEqual(computed, "d 2028-02-29 r 2028-02-28")
        _, ctx = everyday059.run("Ile dni minęło od 02.01?", today=fixed)
        self.assertEqual(ctx, "y od 2.1")
        self.assertIn("57 dni.", everyday059.run("2028", ctx, today=fixed)[0])
        clarify, anchored = everyday059.run("A ile dni do 20 maja?", "d 2028-05-01", today=fixed)
        self.assertIn("od 2028-05-01", clarify)
        self.assertEqual(anchored, "y do 20.5 2028-05-01")
        result, ctx_date = everyday059.run("2028", anchored, today=date(2035, 1, 1))
        self.assertIn("19 dni.", result)
        self.assertNotIn("2035", result)
        self.assertEqual(ctx_date, "d 2028-05-20 r 2028-05-01")
        self.assertIsNone(everyday059.run("A do 20 maja?"))
        for bad in ("od 2.1", "y do 0.1", "y do 31.4", "y od 1.13", "y 2.1", "y od 1.2 x",
                    "y do 1.1 2027-02-29", "y od 1.1 2025-01-01"):
            self.assertIsNone(everyday059.run("2028", bad, today=fixed))
        for text in ("28", "Co mam wpisać?", "Nie rozumiem."):
            self.assertEqual(everyday059.run(text, ctx, today=fixed), (
                "Potrzebuję pełnego roku dla daty 02.01. Wpisz cztery cyfry.", ctx))
        self.assertIn("57 dni.", everyday059.run("Mam na myśli 2028.", ctx, today=fixed)[0])
        for text in ("2028, zapisz", "2028 albo 2029", "W 2028 roku usuń plik"):
            self.assertIsNone(everyday059.run(text, ctx, today=fixed))

    def test_device_clock_through_chat_after_restart(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for text, phrase in (("Ile dni do 29 lutego?", "Podaj też rok"), ("2028", "do 2028-02-29"),
                                 ("Jaki mamy dziś dzień?", "Według zegara urządzenia"), ("A jutro?", "Jutro —")):
                memory = Memory(root / "test.sqlite")
                try:
                    chat = gui.State(Workspace(root), memory, NoModel()).chat
                    before = date.today()
                    result = chat.send(text)["answer"]
                    self.assertIn(phrase, result)
                    if "Podaj też" not in phrase:
                        self.assertTrue(str(before) in result or str(date.today()) in result)
                finally:
                    memory.db.close()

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
