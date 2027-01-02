import unittest

import public_web
import research
import research_checks059 as checks


def requirement(value):
    return f"Program wymaga co najmniej {value} wolnej pamięci RAM."


class ResearchChecks(unittest.TestCase):
    def test_duplicates_keep_numbers(self):
        quote = requirement("8 GB")
        text = checks.summary([None, quote, quote.replace(" ", "   ")])
        self.assertIn("[S2] i [S3] zawierają ten sam fragment", text)
        self.assertNotIn("[S1]", text)
        self.assertEqual(checks.summary(["krótki", "krótki"]), "")
        self.assertEqual(checks.summary([quote * 10, quote * 10]), "")

    def test_same_context_changed_quantity(self):
        qualified = [requirement(x) for x in ("4,5 GB", "4.50GB", "6 GB")]
        self.assertEqual(checks.summary(qualified), "")
        text = checks.summary([q.replace("co najmniej ", "") for q in qualified])
        self.assertIn("[S1] 4,5 GB, [S3] 6 GB", text)
        self.assertNotIn("[S2]", text)
        self.assertNotIn("Program", text)

    def test_avoid_false_positives(self):
        for first, second in (
            ("4.50 GB", "4,5 GB"), ("1 GB", "1024 MB"), ("1 GB", "8 Gb"),
            ("1 000 MB", "2 000 MB"), ("2–3 GB", "3–4 GB"),
            ("2,000 MB", "3,000 MB"), ("2", "3"), ("2 GB/s", "3 GB/s"),
        ):
            with self.subTest(first=first, second=second):
                self.assertEqual(checks.summary([requirement(first), requirement(second)]), "")
                self.assertEqual(checks.summary([requirement(x).replace("co najmniej ", "") for x in (first, second)]), "")
        changed = requirement("4 GB").replace("najmniej", "najwyżej")
        self.assertEqual(checks.summary([requirement("2 GB"), changed]), "")

    def test_do_not_summarize_signed_values_as_positive_or_drop_rate_unit(self):
        for prefix in ("minus", "MINUS", "plus", "−", "-", "±", "∓", "≈", ">", "≤"):
            quotes = [f"Łączny czas zmienił się o {prefix} {n} s podczas testu." for n in (3, 5)]
            self.assertEqual(checks.summary(quotes), "")
        quotes = [f"Limit transferu wynosi teraz {n} GB / s." for n in (3, 5)]
        self.assertEqual(checks.summary(quotes), "")

    def test_at_most_three_sources(self):
        first = requirement("4 GB")
        self.assertEqual(checks.summary([first, None, None, first]), "")

    def test_only_retained_body_quotes_not_snippets_or_failed_reads(self):
        urls = ["https://example.org/a", "https://example.net/b",
                "https://example.com/c", "https://example.eu/d"]
        visited = []

        def read(url):
            visited.append(url)
            if url == urls[0]:
                raise OSError("Private failure message")
            quote = requirement("4 GB" if url != urls[-1] else "8 GB")
            return public_web.extract(f"<title>RAM</title><p>{quote}</p>".encode(), url)

        response = {"links": [{"url": u, "snippet": requirement("99 GB")} for u in urls]}
        text, links, saved = research.run(
            "Ile pamięci RAM wymaga program?", "program RAM",
            search=lambda _: response, reader=read)
        self.assertEqual(visited, urls)
        self.assertEqual(links, urls[1:])
        self.assertEqual([a["url"] for a in saved], links)
        self.assertIn("[S1] i [S2] zawierają ten sam fragment", text)
        self.assertNotIn("Źródła różnią się podaną wartością.", text)
        self.assertNotIn("Ta sama wartość w różnym zapisie.", text)
        self.assertIn(requirement("4 GB"), text)
        self.assertIn(requirement("8 GB"), text)
        self.assertIn("[S3] https://example.eu/d", text)
        for omitted in (urls[0], "99 GB", "Private failure"):
            self.assertNotIn(omitted, text)


if __name__ == "__main__":
    unittest.main()
