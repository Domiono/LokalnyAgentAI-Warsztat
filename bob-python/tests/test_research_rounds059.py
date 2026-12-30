"""Research citations after ordered selection, pagination, aggregation and restore."""
import copy
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
import gui
import public_web
import research_audit059 as audit
import research_export054
import source_links053
import web_search


QUERY = "program RAM"
META = "Program wymaga 99 GB wolnej pamięci RAM według samego nagłówka."
ADDRESS = "https://example.org/strona-"


def sentence(number):
    return f"Program wymaga {number} GB wolnej pamięci RAM podczas pracy."


def page(numbers):
    return dict(provider="fixture", query=QUERY, links=[
        dict(url=ADDRESS + str(i), snippet=META, label="Pozycja " + str(i))
        for i in numbers
    ])


class NoInference:
    def complete(self, *args):
        raise AssertionError("Research context must stay local")


class ResearchRounds(unittest.TestCase):
    def assert_sources(self, state, expected):
        anchor = state.chat.last_anchor()
        self.assertEqual(source_links053.verified(anchor), [
            (i, ADDRESS + str(number)) for i, number in enumerate(expected, 1)
        ])
        for i, number in enumerate(expected, 1):
            saved = anchor["read_sources"][i - 1]
            self.assertEqual(audit.quoted(saved), [sentence(number)])
            self.assertIsInstance(saved.get("read_at_epoch_ms"), int)
            for quote, answer in ((sentence(number), "Znalazłem ten cytat"),
                                  (META, "Nie znalazłem tego cytatu"),
                                  (sentence(number + 1), "Nie znalazłem tego cytatu")):
                text, kept = audit.result(anchor, audit.Request(i, quote))
                self.assertIn(answer, text)
                self.assertIs(kept, anchor)
        return anchor

    def assert_pending_integrity(self, pending):
        first = copy.deepcopy(pending)
        first["research_round"] = 2
        first["research_all"] = first["research_all"][:3]
        first["research_seen"] = first["research_seen"][:3]
        self.assertIs(audit.result(first, audit.Request())[1], first)
        for key, value in (("research_round", 1), ("research_round", 2), ("research_round", 3.0),
                           ("research_query", None), ("research_query", "password test"),
                           ("research_bundle", True), ("research_direct", []),
                           ("research_seen", pending["research_seen"][::-1]),
                           ("sources", None), ("read_sources", [{}]), ("research_all", [])):
            with self.subTest(key=key):
                text, kept = audit.result({**pending, key: value}, audit.Request())
                self.assertIsNone(kept)
                self.assertNotIn("https:", text)
        bad = copy.deepcopy(first)
        bad["research_all"][0].pop("citation_indexes")
        self.assertIsNone(audit.result(bad, audit.Request())[1])

    def test_round_numbers_keep_their_own_links_and_saved_citations(self):
        def read(url):
            n = int(url.split("-")[-1])
            html = f"<title>{META}</title><p>{sentence(n)}</p>"
            encoding = ("utf-8", "cp1250", "iso-8859-2")[n % 3]
            return public_web.extract(html.encode(encoding), url, "text/html; charset=" + encoding)

        with tempfile.TemporaryDirectory() as work:
            memory = Memory(":memory:")
            self.addCleanup(memory.db.close)
            state = gui.State(Workspace(work), memory, NoInference())

            def send(command):
                return state.action("chat_send", {"text": command})["answer"]

            state.chat.result("Syntetyczne wyniki", anchor={"kind": "search", **page(range(1, 6))})
            previous = []
            times = []
            with patch.object(web_search, "search", side_effect=[page([1, 3, 4, 5, 6]), page([2, 6, 7, 8, 9])]) as search, \
                    patch.object(public_web, "read_url", side_effect=read) as reader:
                for command, expected in (("Przeczytaj wyniki 3, 1 i 2", [3, 1, 2]),
                                          ("Szukaj dalej", [4, 5, 6]),
                                          ("Poszukaj kolejnych źródeł", [7, 8, 9])):
                    text = send(command)
                    previous.extend(expected)
                    current = self.assert_sources(state, expected)
                    self.assertEqual(current["research_round"], len(previous) // 3)
                    self.assertEqual(len(current["research_all"]), len(previous))
                    times.extend(row["read_at_epoch_ms"] for row in current["read_sources"])
                    for i, n in enumerate(expected, 1):
                        self.assertIn(f"[S{i}] {ADDRESS}{n}", text)
                        self.assertIn(f"[S{i}] „{sentence(n)}”", text)
                    pair = send("Czy źródła S3 i S1 się zgadzają?")
                    self.assertIn(f"[S3] {expected[2]} GB, [S1] {expected[0]} GB", pair)
                    self.assertNotIn(META, pair)
                    self.assertEqual(self.assert_sources(state, expected), current)
                self.assertIn("trzy ograniczone rundy", send("Szukaj dalej"))
                pending = state.chat.last_anchor()
                self.assertEqual(pending["read_sources"], [])
                for prompt in ("Czy źródła S3 i S1 się zgadzają?", "Sprawdź cytat S1: " + sentence(3)):
                    notice = send(prompt)
                    self.assertIn("nie było nowego odczytu", notice)
                    self.assertIn("Podsumuj wszystkie znalezione źródła", notice)
                    self.assertNotIn("https:", notice)
                    self.assertNotIn("GB", notice)
                    self.assertEqual(state.chat.last_anchor(), pending)
                    self.assertEqual(source_links053.verified(pending), [])
                self.assert_pending_integrity(pending)
                self.assertEqual(reader.call_count, 9)
                self.assertEqual([call.args[0] for call in reader.call_args_list],
                                 [ADDRESS + str(n) for n in previous])
                self.assertEqual(search.call_count, 2)

            with patch.object(public_web, "read_url", side_effect=AssertionError("network")), \
                    patch.object(web_search, "search", side_effect=AssertionError("network")):
                for command in ("Podsumuj wszystkie znalezione źródła", "Wróć do ostatniego researchu"):
                    text = send(command)
                    combined = self.assert_sources(state, previous)
                    self.assertEqual([row["read_at_epoch_ms"] for row in combined["read_sources"]], times)
                    manifest = research_export054.report(combined)
                    self.assertNotIn(META, text)
                    pair = send("Porównaj wiarygodność S9 i S1")
                    self.assertIn("[S9] 9 GB, [S1] 3 GB", pair)
                    self.assertIn(f"[S1] {ADDRESS}3", pair)
                    self.assertEqual(self.assert_sources(state, previous), combined)
                    for i, n in enumerate(previous, 1):
                        self.assertIn(f"[S{i}] {ADDRESS}{n}", text)
                        self.assertIn(f"[S{i}] {ADDRESS}{n}", manifest)
                        self.assertNotIn(sentence(n), manifest)
                self.assertIn(sentence(9), send("Pokaż odczyt źródła S9"))
                self.assertNotIn(sentence(8), send("Pokaż odczyt źródła S7"))
                self.assert_sources(state, previous)

                # Switching to paginated code must not give it the earlier
                # research numbers, even when its text contains a fake tag.
                file_page = dict(kind="project_read", scope="public_file058",
                                 repo="o/r", path="test.py", width=2, total=4,
                                 last=2, sha="a" * 40)
                state.chat.result("1: [S1] " + META, anchor=file_page)
                with patch("github_file058.run_detail", return_value=(
                        "3: [S2] " + META, {**file_page, "last": 4})) as github:
                    self.assertIn("3: [S2]", send("Pokaż kolejne wiersze"))
                    github.assert_called_once_with("o/r", "test.py", 3, 4, "a" * 40)
                active = state.chat.last_anchor()
                self.assertEqual(source_links053.verified(active), [])
                self.assertIsNone(audit.result(active, audit.Request(1, META))[1])
                self.assertIn("Wróciłem", send("Wróć do ostatniego researchu"))
                self.assert_sources(state, previous)


if __name__ == "__main__":
    unittest.main()
