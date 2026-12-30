import unittest
from unittest.mock import patch

import docs_lookup059 as docs
import public_web
import web_search

LIBRARY = "https://docs.python.org/3/library/exceptions.html"
BUILTINS = "https://docs.python.org/3/builtins/exceptions.html"
DESCRIPTION = "A requested key in a mapping cannot be found in this test example."


def sample(name="KeyError", url=BUILTINS):
    html = (f"<title>Test</title><main><p>Unrelated introduction about KeyError, not the definition.</p>"
            f"<dt>exception <strong>{name}</strong> ¶</dt>"
            f"<dd><p hidden>Do not use hidden page content as evidence.</p>"
            f"<p>{DESCRIPTION}</p></dd></main>")
    return public_web.extract(html.encode(), url)


class DocsLookup(unittest.TestCase):
    def test_explicit_and_versioned_routes(self):
        for prompt, expected in (
            ("Co oznacza błąd KeyError w Pythonie?", "Python 3 KeyError"),
            ("Jak naprawić TypeError w Pythonie 3.12?", "Python 3.12 TypeError"),
            ("Proszę sprawdź w dokumentacji Pythona 3.10 wyjątek IndexError.", "Python 3.10 IndexError"),
            ("Sprawdz ModuleNotFoundError w dokumentacji Pythona", "Python 3 ModuleNotFoundError"),
        ):
            with self.subTest(prompt=prompt):
                self.assertEqual(docs.request(prompt).query, expected)

    def test_never_accept_unrelated_private_or_negated_requests(self):
        for text in ("Co oznacza KeyError?", "Nie sprawdzaj KeyError w dokumentacji Pythona",
                     "Sprawdz nieznanyblad w dokumentacji Pythona", "Napraw projekt test.py",
                     "Co oznacza KeyError w Pythonie? token: prywatny",
                     "Co oznacza ValueError w Pythonie 3.12/private",
                     "Jak naprawić KeyError w Pythonie\nTraceback (most recent call last):",
                     "Co oznacza błąd KeyError w Pythonie 3.12.1?",
                     "Co oznacza TypeError w JavaScript?", "X" * 10000, None):
            self.assertIsNone(docs.request(text), text)

    def test_exact_capture_and_preview(self):
        prompt = docs.request("Co oznacza KeyError w Pythonie?")
        for url in (LIBRARY, BUILTINS):
            seen, preview, progress = [], [], []
            with patch.object(web_search, "search", side_effect=AssertionError("web search")):
                answer, links, sources = docs.run(
                    prompt, progress.append, preview.append,
                    reader=lambda target: seen.append(target) or sample(url=url))
            self.assertEqual(seen, [LIBRARY])
            self.assertEqual(links, [url])
            self.assertIn(f"[S1] {url}", answer)
            self.assertIn("Wskazówka lokalna", answer)
            self.assertIn(DESCRIPTION, answer)
            self.assertEqual(preview, [{"url": url, "title": "Python 3 KeyError", "text": DESCRIPTION}])
            self.assertEqual(sources[0]["excerpts"], ["exception KeyError ¶", DESCRIPTION])
            self.assertEqual(len(progress), 2)
            self.assertNotIn("Unrelated", answer)
            self.assertNotIn("hidden", answer)

    def test_invalid_page_version_or_exception_gets_no_citation(self):
        item = docs.request("Jak naprawić KeyError w Pythonie 3.12?")
        for page in [sample(), sample(url="https://docs.python.org/3.12/reference/other.html"),
                     sample("ValueError", "https://docs.python.org/3.12/library/exceptions.html"),
                     sample(url="https://docs.example.org/3.12/library/exceptions.html")]:
            answer, links, sources = docs.run(item, reader=lambda _: page)
            self.assertNotIn("[S1]", answer)
            self.assertEqual((links, sources), ([], []))
            self.assertIn("Nie udało mi się potwierdzić", answer)

    def test_other_heading_or_late_entry_is_not_a_definition(self):
        for values in (["exception KeyError ¶"], ["exception KeyError ¶", "exception AnotherError " * 3],
                       ["exception NotKeyError ¶", DESCRIPTION],
                       ["intro"] * 299 + ["exception KeyError ¶", DESCRIPTION]):
            self.assertIsNone(docs._passage(values, "KeyError"))

    def test_unavailable_network_never_sends_a_search_query(self):
        with patch.object(web_search, "search", side_effect=AssertionError("web search")), \
                patch.object(public_web, "read_url", side_effect=OSError("private diagnostic")) as read:
            answer, links, sources = docs.run(docs.request("Co oznacza TypeError w Pythonie?"))
        read.assert_called_once_with(LIBRARY)
        self.assertIn("Wskazówka lokalna", answer)
        self.assertNotIn("private diagnostic", answer)
        self.assertEqual((links, sources), ([], []))

    def test_all_supported_exception_names(self):
        for name in docs._HINTS:
            item = docs.request(f"Co oznacza błąd {name} w Pythonie?")
            _, links, _ = docs.run(item, reader=lambda _: sample(name))
            self.assertEqual(links, [BUILTINS], name)


if __name__ == "__main__":
    unittest.main()
