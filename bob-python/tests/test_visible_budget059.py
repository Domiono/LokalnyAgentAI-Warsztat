from html.parser import HTMLParser
import unittest
from unittest.mock import patch

import evidence_blocks
import public_web
import research_audit059
import web_tables055


URL = "https://example.org/docs"
HEAD = "<table><tr><th>Title</th><th>Number</th></tr>"
ROW = "<tr><td>Report</td><td>54</td></tr>"


def page(html):
    return public_web.extract(html.encode(), URL)


class VisibleBudget(unittest.TestCase):
    def test_one_tokenizer_drives_body_links_and_tables(self):
        html = ("<title>Test docs</title><nav><a href='/next'>Continue</a></nav><main>"
                "<h2>Section</h2><p>Long enough paragraph for testing the reader.</p>"
                + HEAD + ROW + "</table></main>")
        original = HTMLParser.feed
        calls = []
        def feed(parser, data):
            calls.append(type(parser))
            return original(parser, data)
        with patch.object(HTMLParser, "feed", feed):
            result = page(html)
        self.assertEqual(calls, [public_web.Reader])
        self.assertEqual(result["table_capture"], web_tables055.extract(html.encode()))
        self.assertEqual(result["links"], [{"url": "https://example.org/next", "label": "Continue"}])
        self.assertEqual(result["headings"], ["Section"])
        self.assertEqual(result["evidence"][1:], evidence_blocks.blocks(html.encode(), 300, body_only=True))

    def test_repeated_tiny_inline_nodes_and_one_large_node_are_bounded(self):
        collector = evidence_blocks.Collector()
        for _ in range(25000):
            collector.handle_data("x")
        self.assertEqual(collector.buf_size, evidence_blocks.MAX_BLOCK)
        self.assertLessEqual(len(collector.buf), evidence_blocks.MAX_BLOCK)
        collector.flush()
        self.assertEqual((collector.buf_size, collector.buf), (0, []))
        collector.handle_data("x" * 1000000)
        self.assertEqual(collector.buf_size, evidence_blocks.MAX_BLOCK)
        self.assertEqual(len(collector.buf[0]), evidence_blocks.MAX_BLOCK)
        html = "<main><p>" + "x" * 300000 + "</p><p>Another paragraph is still available.</p></main>"
        result = page(html)
        self.assertIn("Another paragraph is still available.", result["evidence"])
        self.assertTrue(all(len(item) <= 340 for item in result["evidence"]))

    def test_wrap_does_not_make_a_part_of_a_quantity_verifiable(self):
        for value, wrong in (
                ("1 024 PLN", "024 PLN w tym raporcie"),
                ("1 024 GB", "024 GB w tym raporcie"),
                ("− 4 GB", "4 GB w tym raporcie"),
                ("4 – 8 GB", "8 GB w tym raporcie"),
                ("4 GB / s", "Limit wynosi 4 GB"),
                ("minus 4 stopnie", "4 stopnie w tym raporcie"),
                ("1 024,5 GB", "024,5 GB w tym raporcie"),
                ("0,5 %", "Limit wynosi 0,5"),
                ("4 °C", "Limit wynosi 4"),
                ("2 345 678 PLN", "678 PLN w tym raporcie")):
            for at in range(310, 341):
                with self.subTest(value=value, at=at):
                    prefix = ("Opis liniowy " * 35)[:at-14].rstrip() + " Limit wynosi "
                    suffix = " w tym raporcie z poprzedniego pomiaru."
                    rows = page("<p>" + prefix + "<b>" + value.replace(" ", "&#8239;") + "</b>"
                                + suffix + "</p>")["evidence"]
                    self.assertEqual(" ".join(rows), prefix + value + suffix)
                    self.assertTrue(all(len(row) <= 340 for row in rows))
                    self.assertTrue(any(value in row for row in rows))
                    self.assertFalse(any(research_audit059.contains(row, wrong) for row in rows))

    def test_oversized_number_is_omitted_without_losing_the_next_sentence(self):
        another = "Dalej zachowany jest pełny tekst następnego opisu."
        for value in ("1" * 400 + " PLN", "1" + " 000" * 110 + " PLN"):
            self.assertEqual(page("<p>" + value + " " + another + "</p>")["evidence"], [another])
        # Do not keep a quantity cut by the block budget.
        self.assertEqual(list(evidence_blocks._chunks("Ostatni pełny opis. 1 024 G", True)),
                         ["Ostatni pełny opis."])

    def test_never_parse_oversized_input_or_keep_unlimited_nesting(self):
        with patch.object(HTMLParser, "feed", side_effect=AssertionError):
            for bad in (b"<main>" + b"x" * public_web.MAX_BYTES, "invalid type"):
                with self.assertRaises(ValueError):
                    public_web.extract(bad, URL)
        with self.assertRaises(ValueError):
            page("<div>" * (evidence_blocks.MAX_DEPTH + 1))

    def test_large_tables_still_check_rectangularity_beyond_kept_rows(self):
        full = HEAD + ROW * 80 + "</table>"
        result = page(full)["table_capture"]
        self.assertEqual(len(result["tables"][0]), web_tables055.MAX_ROWS)
        self.assertTrue(result["limited"])
        malformed = HEAD + ROW * 80 + "<tr><td>unmatched</td></tr></table>"
        result = page(malformed)["table_capture"]
        self.assertEqual(result["tables"], [])
        self.assertEqual(result["skipped"], 1)

    def test_discarded_wide_rows_do_not_retain_all_cells(self):
        reader = web_tables055.Collector()
        reader.feed("<table><tr>" + "<td>extra</td>" * 2000)
        self.assertEqual(len(reader.row), web_tables055.MAX_COLS)
        self.assertTrue(reader.table["bad"])
        reader.feed("</tr></table>")
        self.assertEqual(reader.capture()["tables"], [])

    def test_hidden_table_labels_and_headers_do_not_become_retained_content(self):
        html = (HEAD + "<tr><td>Report<span aria-hidden=' TRUE '>Omit</span></td>"
                "<td>54</td></tr></table>")
        info = page(html)
        self.assertEqual(info["table_capture"]["tables"][0][1], ["Report", "54"])
        self.assertNotIn("Omit", str(info))

    def test_metadata_buffers_have_local_limits_and_reset_per_tag(self):
        reader = public_web.Reader()
        reader.handle_starttag("title", [])
        reader.handle_data("x" * 10000)
        self.assertEqual(reader.buf_size, 1800)
        reader.handle_endtag("title")
        reader.handle_starttag("a", [("href", "/first")])
        reader.handle_data("y" * 5000)
        self.assertEqual(reader.link_size, 400)
        reader.handle_endtag("a")
        reader.feed("<a href='/second'>Two</a><h2>Next</h2>")
        self.assertEqual(reader.raw_links[-1], ("/second", "Two"))
        self.assertEqual(reader.headings, ["Next"])


if __name__ == "__main__":
    unittest.main()
