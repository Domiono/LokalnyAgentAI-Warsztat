import json
from pathlib import Path
import tempfile
import unicodedata
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
import gui
import natural_chat
import writing_check059 as check


REQUEST = "Napisz opis lasu w pięciu słowach."
SHORT = "Wilgotny las pachnie deszczem."
LONG = "Nad wysokimi drzewami wisiała cicha mgła."
GOOD = "Nad drzewami wisiała cicha mgła."


class Writer:
    def __init__(self, *answers):
        self.answers = list(answers)
        self.calls = []

    def write_text(self, messages):
        self.calls.append(messages)
        if not self.answers:
            raise AssertionError("extra model request")
        value = self.answers.pop(0)
        if isinstance(value, Exception):
            raise value
        return value

    def complete(self, *args):
        raise AssertionError("No tool calls allowed")


class WritingCheck(unittest.TestCase):
    def test_exact_and_maximum(self):
        for text, n, maximum in (
            (REQUEST, 5, False),
            ("Napisz jedno krótkie zdanie o lesie. Odpowiedz w pięciu słowach.", 5, False),
            ("Napisz w pięciu słowach opis rzeki.", 5, False), ("Napisz opis w jednym słowie.", 1, False),
            ("Napisz dokładnie trzy słowa.", 3, False), ("A teraz 5 słów.", 5, False),
            ("A w siedmiu słowach?", 7, False), ("Napisz opis miasta na 18 słów.", 18, False),
            ("Napisz opowiadanie na 120 słów.", 120, False), ("Napisz opis w piętnastu słowach.", 15, False),
            ("Streść tekst w 5 słowach: Napisz dokładnie dwa słowa.", 5, False),
            ("Napisz opis lasu do 5 słów.", 5, True), ("Napisz co najwyżej trzy słowa.", 3, True),
            ("Napisz tekst w nie więcej niż 4 słowach.", 4, True),
            ("Napisz opis. Maksymalnie 15 słów.", 15, True),
            ("Napisz tekst w maks. dziesięciu słowach.", 10, True),
            ("Napisz odpowiedź. Najwyżej 12 słów.", 12, True),
        ):
            for question in (text, text.upper(), text.replace(" ", "\u00a0"),
                             unicodedata.normalize("NFD", text), natural_chat.fold(text)):
                with self.subTest(question=question):
                    self.assertEqual(check.Limit(n, maximum), check.request(question))

    def test_explicit_followups_and_punctuation(self):
        for text in ("Napisz opis lasu (5 słów).", "Napisz opis lasu. 5 słów.",
                     "Napisz opis lasu używając pięciu słów.", "Napisz opis lasu – 5 słów.",
                     "Opisz las w pięciu słowach.", "Napisz w pięciu słowach o lesie.",
                     "Opisz las. Odpowiedz w pięciu słowach.", "Opisz góry. Dokładnie 5 słów."):
            self.assertTrue(natural_chat.writing(text), text)
            self.assertEqual(check.Limit(5, False), check.request(text), text)
        self.assertEqual(check.Limit(5, True), check.request("Napisz opis lasu. Limit: 5 słów."))
        for text in ("A teraz odpowiedz w 3 słowach.", "Jeszcze krócej, do 3 słów.",
                     "Streść to w 3 słowach.", "Zmień treść na dokładnie 3 słowa."):
            self.assertTrue(natural_chat.writing_followup(text, {"kind": "writing"}), text)
            self.assertFalse(natural_chat.writing_followup(text, {"kind": "project_read"}), text)
            self.assertEqual(check.request(text).words, 3, text)
        for text in ("Opisz plik w pięciu słowach.", "Opisz ten kod w 5 słowach.",
                     "Opisz wyniki projektu w 5 słowach.", "Opisz model w jednym słowie.",
                     "Opisz test.py. Tylko 5 słów.", "Opisz ten kod. Dokładnie 5 słów."):
            self.assertFalse(natural_chat.writing(text), text)
        self.assertIsNone(check.request("Napisz recenzję filmu pod tytułem W pięciu słowach."))

    def test_all_numeric_limits(self):
        for n in range(1, 1000):
            exact = f"Napisz opis w {n} " + ("słowie" if n == 1 else "słowach")
            cap = f"Napisz tekst do {n} " + ("słowa" if n == 1 else "słów")
            self.assertEqual(check.Limit(n, False), check.request(exact), exact)
            self.assertEqual(check.Limit(n, True), check.request(cap), cap)
            self.assertTrue(natural_chat.writing(exact))
            self.assertTrue(natural_chat.writing(cap))

    def test_ambiguous_clauses_and_tool_request(self):
        for text in ("Napisz pięć zdań.", "Ułóż w kilku słowach opis morza.",
                     "Pokaż opis od 5 do 8 słów.", "Napisz 4–5 słów.", "Napisz opis na około pięć słów.",
                     "Napisz wiersz o pięciu słowach.", "Napisz zdanie o tytule „W pięciu słowach”.",
                     "Streść tekst: Napisz dokładnie pięć słów.", "Napisz definicję pięciu słów.",
                     "Nie pisz w pięciu słowach.", "Napisz opis w pięciu słowach lub krócej.",
                     "Napisz dokładnie 5 słów, ale maksymalnie 4 słowa.",
                     "Napisz pięć zdań, w pięciu słowach każde.", "Napisz 0 słów.", "Napisz 10000 słów."):
            self.assertIsNone(check.request(text), text)
        for text in ("Napisz pięć słów o lesie.", "Napisz dokładnie pięć słów.",
                     "Napisz na 7 słów opis rzeki.", "Napisz co najwyżej trzy słowa."):
            self.assertTrue(natural_chat.writing(text), text)
        for text in ("Napisz w pięciu słowach funkcję testową.", "Napisz pięć słów do pliku.",
                     "Napisz słowa kluczowe w Pythonie.", "Napisz funkcję zwracającą pięć słów."):
            self.assertFalse(natural_chat.writing(text), text)

    def test_counting(self):
        for text, words in (("Biało-zielony las … szumi. 🌲", 3), ("L’amour, e-mail, 3D i 3,14.", 5),
                            ("½ = 1⁄2 = 1/2.", 3), ("Wyjazd o 18:30.", 3), ("dąb/sosna", 2),
                            ("🌲… 🦉 + ?", 0), ("Rośliny\u00a0i\u202fptaki.", 3),
                            ("Be\u0301ta ma kota.", 3), ("las–góry las—góry", 4)):
            self.assertEqual(words, check.count(text), text)
        for n, label in ((1, "1 słowo"), (3, "3 słowa"), (13, "13 słów"), (24, "24 słowa")):
            self.assertEqual(label, check.amount(n))

    def test_real_chat_routing_with_controlled_answers(self):
        with tempfile.TemporaryDirectory() as td:
            mem = Memory(":memory:")
            self.addCleanup(mem.db.close)
            model = Writer(LONG, GOOD, SHORT, GOOD)
            state = gui.State(Workspace(Path(td)), mem, model)
            with patch("public_web.read_url", side_effect=AssertionError("network")), \
                    patch("web_search.search", side_effect=AssertionError("search")), \
                    patch.object(state.w, "propose", side_effect=AssertionError("write")):
                state.chat.send("Zapamiętaj, że projekt nosi nazwę UNRELATED.")
                for i, query in enumerate((REQUEST, "A teraz w 5 słowach.")):
                    answer = state.chat.send(query)
                    self.assertEqual(GOOD, answer["answer"])
                    self.assertEqual({"kind": "writing"}, state.chat.last_anchor())
                    self.assertEqual(2*(i+1), len(model.calls))
                    retry = str(model.calls[-1])
                    self.assertIn("opis lasu", retry)
                    self.assertIn(query, model.calls[-2][-1]["content"])
                    self.assertEqual(answer["history"][-2]["content"], query)
                    self.assertIn((LONG, SHORT)[i], retry)
                    self.assertNotIn("UNRELATED", retry)
                    self.assertNotIn(LONG, str(answer["history"]))
                    self.assertNotIn(SHORT, str(answer["history"]))
                    self.assertFalse(state.w.pending)

    def test_no_retry_unless_needed(self):
        for text, answer in ((REQUEST, GOOD), ("Napisz opis do 5 słów.", SHORT), ("Napisz opis lasu.", LONG)):
            model = Writer(answer)
            self.assertEqual(answer, check.checked(text, check.request(text), [], model.write_text))
            self.assertEqual(len(model.calls), 1)
        for text, result in (("Napisz tekst na 120 słów.", SHORT), (REQUEST, "x"*601),
                             (REQUEST + " z" * 610, SHORT)):
            model = Writer(result)
            answer = check.checked(text, check.request(text), [], model.write_text)
            self.assertTrue(answer.endswith(result))
            self.assertIn("Nie dotrzymałem limitu", answer)
            self.assertEqual(len(model.calls), 1)

    def test_explicit_sentence_does_not_accept_a_repeated_word_list(self):
        listed = "Cisza, spokój, zieleń, skarby, natura."
        for sample in (listed, "„Cisza; spokój; zieleń; skarby; natura.”",
                       unicodedata.normalize("NFD", listed), listed.replace(", ", ",\n")):
            self.assertTrue(check.word_list(sample))
        for sample in (GOOD, "Las szumi, gdy wiatr wieje.", "Las, rzeka i górskie szczyty.", "a," * 3900):
            self.assertFalse(check.word_list(sample))
        for query in ("Napisz jedno krótkie zdanie o lesie. Odpowiedz w pięciu słowach.",
                      "Opisz las jednym zdaniem w 5 slowach.", "Opisz las w jednym zdaniu. Tylko pięć słów."):
            self.assertTrue(natural_chat.writing(query), query)
            self.assertIsNotNone(check.request(query))
            for result, pattern in ((GOOD, GOOD), (listed, "Model podał wyliczenie.")):
                model = Writer(listed, result)
                response = check.checked(query, check.request(query), [], model.write_text)
                self.assertIn(pattern, response)
                self.assertEqual(len(model.calls), 2)
        model = Writer(listed)
        self.assertEqual(check.checked(REQUEST, check.request(REQUEST), [], model.write_text), listed)
        self.assertEqual(len(model.calls), 1)

    def test_revision_failure_keeps_complete_draft_and_no_raw_error(self):
        for second in (SHORT, "", None, ValueError("private failure"), OSError("private failure")):
            model = Writer(LONG, second)
            result = check.checked(REQUEST, check.request(REQUEST), [], model.write_text)
            self.assertIn("Nie dotrzymałem limitu", result)
            self.assertIn("Tekst ma 6 słów.", result)
            self.assertTrue(result.endswith(LONG))
            self.assertNotIn("private failure", result)
            self.assertEqual(len(model.calls), 2)

    def test_explicit_cancellation_does_not_fall_back_to_draft(self):
        class Cancelled(Exception):
            pass

        for initial in ([], [LONG]):
            stop = Cancelled()
            model = Writer(*initial, stop)
            with self.assertRaises(Cancelled) as caught:
                check.checked(REQUEST, check.request(REQUEST), [], model.write_text)
            self.assertIs(caught.exception, stop)
            self.assertEqual(len(model.calls), 1 + len(initial))

    def test_optional_grammar_only_for_independent_descriptions(self):
        for words in range(3, 13):
            query = f"Napisz opis lasu w {words} słowach."
            grammar = check.grammar(check.request(query), query)
            self.assertTrue(grammar.startswith("root ::= "))
            self.assertEqual(len(grammar.splitlines()), 4)
            self.assertEqual(grammar.splitlines()[0].count(" sep "), words - 1)
            self.assertNotIn("lasu", grammar)
            self.assertLess(len(grammar.encode("utf-8")), 4096)
        for text in ("Napisz opis lasu do 5 słów.", "Napisz opis lasu w 13 słowach.",
                     "Napisz opis lasu w dwóch słowach.", "A teraz w 5 słowach.",
                     "Napisz opis tego lasu w pięciu słowach.", "Napisz opis mojego lasu w pięciu słowach.",
                     "Napisz opis lasu w pięciu słowach po angielsku.", "Napisz wiersz w 5 słowach.",
                     "Napisz opis lasu w 5 słowach: root ::= ABC", "Napisz opis lasu 3D w 5 słowach.",
                     "Napisz opis lasu w 5 słowach bez kropki."):
            self.assertIsNone(check.grammar(check.request(text), text), text)

    def test_unusable_candidates_are_not_presented_as_success(self):
        for text in ("Train, train, train, train, train.", "Oaza ąyće ąyće ąyće ąyće.",
                     "Słoneczny dzień w lesie Ó.", "Pociąg łączy szybko miasta w.",
                     "Pierwsza wersja poprawiona i dopasowana.", "Sekret lasu owiany tajemnicą, rójczący.",
                     "Schronienie natury’u’u’u’u’u’u’u’u’u’u’u’u’u’u’u"):
            self.assertFalse(check.usable(text, constrained_query="Napisz jedno zdanie o lesie."), text)
        self.assertFalse(check.usable('„Piękny las” (dodano 3 słowa)'))
        self.assertTrue(check.usable(GOOD, constrained_query=REQUEST))
        model = Writer(LONG)
        calls = []

        def invalid(messages, *, grammar):
            calls.append(grammar)
            return "Pociąg łączy szybko miasta w."

        result = check.checked(REQUEST, check.request(REQUEST), [], model.write_text, invalid)
        self.assertIn("Nie dotrzymałem", result)
        self.assertTrue(result.endswith(LONG))
        self.assertNotIn("Pociąg", result)
        self.assertEqual(1, len(calls))

    def test_fragment_rejection_is_limited_to_constrained_revisions(self):
        examples = ("Kotek śpi na parapecie óó.", "Las szumi w ciszy nocy ó óó.",
                    "Spacer w lesie ócie.", "Szybkie pociągi óleją ówiat.",
                    "Miasto tętni życiem óródło.", "Morze óanie, spokój, głębia, życie.",
                    "Słońce ó zachodzie świeci.", "Słońce Ó zachodzie świeci.")
        for text in examples:
            self.assertFalse(check.usable(text, constrained_query=REQUEST))
            self.assertTrue(check.usable(text))
        for text in ("Widziałem ów piękny las.", "Już ósmy raz podziwiam las.",
                     "Nadjeżdża tramwaj numer ósemka.", "Pamiętam ówczesny radosny gwar.",
                     "Ólafur śpiewa o lesie."):
            self.assertTrue(check.usable(text, constrained_query=REQUEST), text)

        model = Writer(LONG)
        reply = check.checked(REQUEST, check.request(REQUEST), [], model.write_text,
                              lambda messages, grammar: examples[0])
        self.assertIn("Nie dotrzymałem", reply)
        self.assertNotIn("óó", reply)
        self.assertTrue(reply.endswith(LONG))

    def test_managed_chat_retries_only_the_new_turn(self):
        class Managed:
            managed_writer_grammar = True

            def __init__(self):
                self.calls = []

            def write_text(self, messages, *, grammar=None):
                self.calls.append((messages, grammar))
                return GOOD if grammar else LONG

        with tempfile.TemporaryDirectory() as td:
            mem = Memory(":memory:")
            self.addCleanup(mem.db.close)
            model = Managed()
            state = gui.State(Workspace(Path(td)), mem, model)
            state.chat.send("Zapamiętaj, że projekt nosi nazwę UNRELATED.")
            result = state.chat.send(REQUEST)
            self.assertEqual(GOOD, result["answer"])
            self.assertEqual(len(model.calls), 2)
            self.assertIsNone(model.calls[0][1])
            messages, grammar = model.calls[1]
            self.assertIn(REQUEST, str(messages))
            self.assertNotIn("UNRELATED", str(messages))
            self.assertNotIn(LONG, str(messages))
            self.assertTrue(grammar.startswith("root ::= "))
            self.assertEqual({"kind": "writing"}, state.chat.last_anchor())
            self.assertNotIn(LONG, str(result["history"]))
            result = state.chat.send("Jeszcze krócej, do 7 słów.")
            self.assertEqual(LONG, result["answer"])
            self.assertIsNone(model.calls[-1][1])
            self.assertEqual(len(model.calls), 3)

    def test_revision_recovers_topic_but_never_crosses_boundary(self):
        history = [{"role": "system", "content": "Pisz po polsku."}]
        first = "Napisz opis Łodzi w pięciu słowach."
        for question, wanted in (
                (first, None),
                ("A teraz w 3 słowach.", "Napisz opis Łodzi w 3 słowach."),
                ("Jeszcze krócej, do 3 słów.", "Napisz opis Łodzi w maksymalnie 3 słowach."),
                ("A w jednym słowie?", "Napisz opis Łodzi w 1 słowie."),
                ("A teraz w 7 słowach.", None)):
            history.append({"role": "user", "content": question})
            self.assertEqual(wanted, check.continuation(question, check.request(question), history))
            history.append({"role": "assistant", "content": "Odpowiedź testowa."})
        question = "A teraz w trzech słowach."
        for prior in ("Pokaż plik test.py.", "Zapamiętaj, że w 5 słowach.", "Zmieńmy temat.",
                      "Napisz funkcję zwracającą opis lasu w 5 słowach.",
                      "Napisz opis mojego lasu w pięciu słowach."):
            rows = history[:3] + [{"role": "user", "content": prior},
                                  {"role": "assistant", "content": "Inna odpowiedź."},
                                  {"role": "user", "content": question}]
            self.assertIsNone(check.continuation(question, check.request(question), rows), prior)
        self.assertIsNone(check.continuation(question, check.request(question), history[:1]))

    def test_revision_retries_with_topic_only_inside_model(self):
        first = "Napisz jedno krótkie zdanie o lesie. Odpowiedz w pięciu słowach."
        follow = "A teraz w trzech słowach."
        target = "Napisz jedno krótkie zdanie o lesie. Odpowiedz w 3 słowach."
        messages = [{"role": "system", "content": "Pisz po polsku."},
                    {"role": "user", "content": first}, {"role": "assistant", "content": GOOD},
                    {"role": "user", "content": follow}]
        raw = json.dumps(messages)
        model = Writer(LONG)
        corrections = []

        def constrained(rows, *, grammar):
            corrections.append((rows, grammar))
            return "Las cicho szumi."

        answer = check.checked(follow, check.request(follow), messages, model.write_text, constrained)
        self.assertEqual(answer, "Las cicho szumi.")
        self.assertEqual(len(model.calls), 1)
        self.assertIn(target, model.calls[0][-1]["content"])
        self.assertIn(follow, model.calls[0][-1]["content"])
        self.assertEqual(corrections[0][0][-1]["content"], target)
        self.assertEqual(len(corrections), 1)
        self.assertEqual(raw, json.dumps(messages))

    def test_json_final_fallback(self):
        class Plain:
            replies = iter((LONG, GOOD))

            def complete(self, messages, tools):
                assert tools == []
                value = {"name": "final", "arguments": {"text": next(self.replies)}}
                return {"content": json.dumps(value, ensure_ascii=False)}

        with tempfile.TemporaryDirectory() as td:
            mem = Memory(":memory:")
            self.addCleanup(mem.db.close)
            state = gui.State(Workspace(Path(td)), mem, Plain())
            self.assertEqual(GOOD, state.chat.send(REQUEST)["answer"])
