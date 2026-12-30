import unittest

import public_web
import research

URL = "https://example.org/bob-a"
TEXT = "Program wymaga co najmniej 4 GB wolnej pamięci RAM."
BAD = "BŁĄD. Program wymaga co najmniej 99 GB wolnej pamięci RAM."


def read_page(html):
    return public_web.extract(html.encode(), URL)


def run(html):
    return research.run(
        "Ile pamięci RAM wymaga program?", "program RAM",
        search=lambda _: {"links": [{"url": URL}]}, reader=lambda _: read_page(html))


class ResearchRead(unittest.TestCase):
    def test_titleless_page(self):
        for html in (f"<p>{TEXT}</p>", f"<main><div>{TEXT}</div></main>", f"<div>{TEXT}</div>"):
            with self.subTest(html=html):
                answer, links, sources = run(html)
                self.assertEqual(links, [URL])
                self.assertIn(TEXT, answer)
                self.assertIn(TEXT, sources[0]["excerpts"])

    def test_hidden_content_and_links(self):
        for attr in ("hidden", "aria-hidden='true'", "style='display: none'", "style='visibility:hidden'"):
            with self.subTest(attr=attr):
                hidden = f"<div {attr}><a href='/bad'>BŁĄD</a><p>{BAD}</p></div>"
                page = read_page(f"<title>QA</title>{hidden}<p>{TEXT}</p>")
                self.assertNotIn("BŁĄD", public_web.format_result(page))
                self.assertEqual(page["links"], [])
                self.assertIn(TEXT, page["evidence"])
                answer, links, sources = run(f"<title>QA</title>{hidden}")
                self.assertNotIn("BŁĄD", answer)
                self.assertEqual((links, sources), ([], []))

    def test_hidden_only_is_not_a_page(self):
        with self.assertRaises(ValueError):
            read_page(f"<p hidden>{BAD}</p>")

    def test_headings_are_not_body_evidence(self):
        html = f"<title>QA</title><h2>{BAD}</h2><p>{TEXT}</p>"
        answer, links, _ = run(html)
        self.assertIn(TEXT, answer)
        self.assertEqual(links, [URL])
        self.assertNotIn("BŁĄD", answer)

    def test_visible_links_outside_main_preserved(self):
        page = read_page(f"<main><div>{TEXT}</div></main>"
                         f"<a href='/valid'>Valid link</a><script>{BAD}</script>")
        self.assertEqual(page["links"], [{"url": "https://example.org/valid", "label": "Valid link"}])
        self.assertNotIn("BŁĄD", public_web.format_result(page))


if __name__ == "__main__":
    unittest.main()
