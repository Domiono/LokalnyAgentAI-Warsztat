import unittest

import public_web
import research

GOOD = "Program wymaga co najmniej 4 GB wolnej pamięci RAM."
OTHER = "Bez związku z zapytaniem pozostaje ten obcy akapit."
ROOT = "https://example.org"
FIRST = ROOT + "/a"
SECOND = ROOT + "/b"
THIRD = ROOT + "/c"


def run(urls, read, exclude=None):
    seen, events, previews = [], [], []

    def fixture(url):
        seen.append(url)
        target, html = read(url)
        return public_web.extract(html.encode(), target)

    result = {"links": [{"url": url} for url in urls]}
    answer, links, sources = research.run(
        "program RAM", "program RAM", search=lambda _: result, reader=fixture,
        progress=events.append, preview=previews.append, exclude=exclude)
    return seen, events, previews, answer, links, sources


class ResearchTrace(unittest.TestCase):
    def test_preview_indices_match_only_accepted_sources(self):
        def read(url):
            if url == FIRST:
                raise OSError("Private failure")
            return url, f"<p>{OTHER if url == SECOND else GOOD}</p>"

        seen, events, previews, answer, links, sources = run([FIRST, SECOND, THIRD], read)
        self.assertEqual(seen, [FIRST, SECOND, THIRD])
        self.assertEqual([x["url"] for x in previews], [SECOND, THIRD])
        self.assertIn("Próba 2/3 · pominięto", previews[0]["text"])
        self.assertNotIn(OTHER, previews[0]["text"])
        self.assertIn("Próba 3/3 · źródło [S1]", previews[1]["text"])
        self.assertIn(GOOD, previews[1]["text"])
        self.assertEqual(links, [THIRD])
        self.assertIn("[S1] " + THIRD, answer)
        self.assertNotIn("Private failure", str(events) + answer)
        self.assertNotIn("Próba", str(sources))

    def test_no_body_means_no_source(self):
        result = run([FIRST], lambda u: (u, "<title>Program RAM</title>"))
        self.assertIn("Brak tekstu do porównania", result[2][0]["text"])
        self.assertNotIn("[S1]", result[3])
        self.assertEqual(result[4:], ([], []))

    def test_canonical_identity_does_not_change_link_spelling_or_path_case(self):
        urls = [ROOT, "https://Example.org:443/", ROOT + "/", FIRST, ROOT + "/A"]
        seen, _, _, _, links, _ = run(urls, lambda u: (u, f"<p>{GOOD}</p>"))
        self.assertEqual(seen, [ROOT, FIRST, ROOT + "/A"])
        self.assertEqual(links, seen)

    def test_redirect_target_not_read_again(self):
        seen, events, previews, _, links, _ = run(
            [FIRST, SECOND], lambda _: (SECOND, f"<p>{GOOD}</p>"))
        self.assertEqual(seen, [FIRST])
        self.assertEqual(links, [SECOND])
        self.assertEqual(len(previews), 1)
        self.assertIn("Pomijam odczytany adres", events[-1])

    def test_two_redirects_to_same_result_are_not_two_sources(self):
        seen, events, previews, answer, links, _ = run(
            [FIRST, SECOND], lambda _: (THIRD, f"<p>{GOOD}</p>"))
        self.assertEqual(seen, [FIRST, SECOND])
        self.assertEqual(links, [THIRD])
        self.assertEqual(len(previews), 1)
        self.assertIn("Przekierowanie", events[-1])
        self.assertIn("powtórzona strona 1", answer)

    def test_repeated_page_in_followup_is_not_requested(self):
        seen, _, previews, answer, links, _ = run(
            [ROOT], lambda u: self.fail("read again"), {"https://Example.org:443/"})
        self.assertEqual((seen, previews, links), ([], [], []))
        self.assertIn("Nie pobierałem", answer)

    def test_other_host_read_is_rejected(self):
        _, _, previews, answer, links, _ = run(
            [ROOT], lambda _: ("https://example.net/", f"<p>{GOOD}</p>"))
        self.assertEqual((previews, links), ([], []))
        self.assertNotIn(GOOD, answer)


if __name__ == "__main__":
    unittest.main()
