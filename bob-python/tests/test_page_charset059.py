"""The production HTTP reader must keep characters exact or decline the page."""
import unittest

import page_charset059
import page_evidence
import public_web
import research
import research_refresh054
from test_read_body059 import URL, response, serve


TEXT = "Zażółć gęślą jaźń. Aplikacja potrzebuje 4 GB wolnej pamięci."
HTML = "<p>" + TEXT + "</p>"
UTF = HTML.encode()
OLD = HTML.encode("cp1250")
BOM = b"\xef\xbb\xbf"


def frame(content_type, data):
    return response(f"Content-Length: {len(data)}", data, content_type)


class Charset(unittest.TestCase):
    def test_exact_polish_from_content_type_bom_or_html_head(self):
        for kind, body in (
                ("text/html", UTF),
                ("text/html", BOM + UTF),
                ("text/html; charset=UTF8", BOM + b"<meta charset='utf-8'>" + UTF),
                ("text/html; ChaRseT = Windows-1250", OLD),
                ("text/html; charset='cp1250'", OLD),
                ('text/html; charset="ISO-8859-2"', HTML.encode("iso8859-2")),
                ("application/xhtml+xml; charset=latin2", HTML.encode("iso8859-2")),
                ("text/html", b"<meta charset=Windows-1250>" + OLD),
                ("text/html", b'<head><title>Opis</title><meta http-equiv="content-type" '
                 b'content="text/html; charset=ISO-8859-2"></head>' + HTML.encode("iso8859-2")),
                ("text/html", b"<style>pre{display:none}</style><meta charset=CP1250>" + OLD)):
            with self.subTest(kind=kind), serve(frame(kind, body)) as client:
                result = public_web.read_url(URL)
                self.assertEqual(result["evidence"], [TEXT])
                self.assertEqual(result["paragraphs"], [TEXT])
                client.close.assert_called_once()

    def test_ascii_western_and_plain_text_manual(self):
        for alias, codec, value in (("ascii", "ascii", "A brief manual in English."),
                                    ("windows-1252", "cp1252", "Un café vaut 1 €."),
                                    ("latin1", "latin1", "Une spécialité française.")):
            with self.subTest(alias=alias), serve(frame("text/plain; charset=" + alias, value.encode(codec))):
                self.assertEqual(public_web.read_url(URL)["evidence"], [value])
        manual = ('<meta charset=unknown><a href="/qa">' + TEXT + '</a>&amp;'
                  '<table><tr><td>test</td></tr></table>')
        with serve(frame("text/plain; charset=cp1250", manual.encode("cp1250"))):
            result = public_web.read_url(URL)
            self.assertEqual(result["evidence"], [manual])
            self.assertEqual(result["links"], [])
            self.assertEqual(result["table_capture"]["tables"], [])

    def test_comment_script_and_article_text_cannot_change_charset(self):
        for prefix in (b"<!-- <meta charset=cp1250> -->", b"<script>'<meta charset=cp1250>'</script>",
                       b"<title><meta charset=cp1250></title>", b"<body><meta charset=cp1250>",
                       b"Text <meta charset=cp1250>", b" " * 1024 + b"<meta charset=cp1250>"):
            with self.subTest(prefix=prefix[:25]):
                self.assertIn(TEXT, public_web.extract(prefix + UTF, URL)["evidence"])

    def test_faulty_or_ambiguous_documents_never_become_source_evidence(self):
        for kind, body in (
                ("text/html", OLD), ("text/html; charset=utf-8", OLD),
                ("text/html; charset=ascii", UTF), ("text/html; charset=untrusted", UTF),
                ("text/html; charset", UTF), ("text/html; charset=utf-8; charset=utf-8", UTF),
                ("text/html; charset=cp1250", BOM + UTF),
                ("text/html", BOM + b"<meta charset=cp1250>" + UTF),
                ("text/html; charset=latin2", b"<meta charset=utf8>" + UTF),
                ("text/html", b"<meta charset=latin2><meta charset=cp1250>" + OLD),
                ("text/html", UTF + b"\x00"), ("text/html", UTF + b"\xc3"),
                ("text/plain; charset=iso-8859-1", b"untrusted\x81"),
                ("text/html", UTF + b"\xed\xa0\x80")):
            with self.subTest(kind=kind), serve(frame(kind, body)):
                with self.assertRaises(page_charset059.Invalid) as failure:
                    public_web.read_url(URL)
                self.assertEqual(public_web.issue(failure.exception), "niepotwierdzone kodowanie tekstu")
                self.assertNotIn("untrusted", str(failure.exception))
        with serve(response("Content-Type: text/html; charset=utf-8", UTF)), self.assertRaises(ValueError):
            public_web.read_url(URL)
        with self.assertRaisesRegex(ValueError, "tekstowa"):
            public_web.extract(UTF, URL, "application/octet-stream")

    def test_invalid_page_produces_no_preview_or_quote_and_keeps_previous_capture(self):
        old = page_evidence.anchor(public_web.extract(UTF.replace(b"4 GB", b"2 GB"), URL))
        kept = {"kind": "research", "sources": [URL], "read_sources": [old]}
        with serve(frame("text/html", OLD), frame("text/html", OLD), frame("text/html; charset=cp1250", OLD)):
            previews = []
            text, links, saved = research.run(
                "aplikacja", "aplikacja", search=lambda _: {"links": [{"url": URL}]}, preview=previews.append)
            self.assertEqual((links, saved, previews), ([], [], []))
            self.assertNotIn(TEXT, text)
            failed, saved = research_refresh054.run(kept, 1)
            self.assertIs(saved, kept)
            self.assertIn("niepotwierdzone kodowanie tekstu", failed)
            self.assertIn("Zachowuję poprzednie fragmenty", failed)
            success, new = research_refresh054.run(saved, 1)
            self.assertIn(TEXT, new["excerpts"])
            self.assertIn(TEXT, success)
            self.assertNotIn(TEXT, old["excerpts"])


if __name__ == "__main__":
    unittest.main()
