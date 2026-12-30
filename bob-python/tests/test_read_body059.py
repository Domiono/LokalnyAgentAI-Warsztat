"""Small in-memory HTTP responses for the public-document reader."""
from contextlib import contextmanager
import http.client
import socket
import ssl
from io import BytesIO
import unittest
from unittest.mock import patch

import direct_compare055
import page_evidence
import public_web
import research
import research_refresh054
import research_stop059 as stop


URL = "https://example.org/a"
TEXT = "Program wymaga co najmniej 4 GB wolnej pamięci RAM."
PAGE = ("<p>" + TEXT + "</p>").encode("utf-8")
SIZE = f"Content-Length: {len(PAGE)}"
CHUNKS = "Transfer-Encoding: chunked"
CHUNK = f"{len(PAGE):x};format=html\r\n".encode("ascii") + PAGE + b"\r\n"
UNFINISHED = (CHUNK + b"0\r\n", CHUNK + b"0\r\nX-Trace: t\r\n",
              CHUNK[:-2] + b"xx0\r\n\r\n", CHUNK + b"0\r\nx\r\n\r\n")


class MemorySocket:
    def __init__(self, data):
        self.data = data

    def makefile(self, _mode):
        return BytesIO(self.data)


def response(headers, data, content_type="text/html; charset=UTF-8"):
    raw = (f"HTTP/1.1 200 OK\r\nContent-Type: {content_type}\r\n" +
           headers + ("\r\n" if headers else "") + "\r\n").encode("ascii")
    result = http.client.HTTPResponse(MemorySocket(raw + data))
    result.begin()
    return result


@contextmanager
def serve(*replies):
    """Use the production response parser. Replace only the HTTPS transport."""
    with patch.object(public_web, "pinned_ip", return_value="192.0.2.1"), \
            patch.object(public_web, "PinnedHTTPS") as transport:
        transport.return_value.getresponse.side_effect = replies
        try:
            yield transport.return_value
        finally:
            for reply in replies:
                reply.close()


class Body(unittest.TestCase):
    def test_public_addresses_are_unambiguous_before_contacting_the_network(self):
        root = "https://example.org"
        for url in (root, root + "/", "https://Example.org:443/manual",
                    root + "/Procent%20i%20%25", root + "/Rozdzia%C5%82", root + "/File%3AWood",
                    root + "/folder/file-v1.2.html", root + "/%40types/x"):
            self.assertEqual(public_web.validate(url)[0], "example.org")
        with patch("public_web.pinned_ip", side_effect=AssertionError("network")):
            for url in ("https://@example.org/", "https://:x@example.org", root + ":", root + ":0443/",
                        " " + root, root + "?", root + "#", root + "/bad\tpath",
                        root + "/control%00", root + "/control%0A", root + "/control%7f", root + "/path%C2%80",
                        root + "/path%ZZ", root + "/path%", root + "/path%F0", root + "/path%252E",
                        root + "/path%E2%80%AE", root + "/login", root + "/%6cogin", root + "/admin",
                        root + "/path%3Fquery", root + "/path%23fragment"):
                with self.subTest(url=url), self.assertRaises(ValueError):
                    public_web.read_url(url)

    def test_two_explicit_sources_must_be_distinct(self):
        root = "https://example.org"
        text = f"Porownaj strony {root} i https://ExAMple.org:443/ na temat program RAM"
        self.assertEqual(direct_compare055.requested(text), ("", "", ""))
        with patch("public_web.read_url", side_effect=AssertionError("network")), self.assertRaises(ValueError):
            direct_compare055.run(root, "https://ExAMple.org:443/", "program RAM")
        other = f"Porownaj strony {URL} i {root}/A na temat program RAM"
        self.assertEqual(direct_compare055.requested(other)[:2], (URL, root + "/A"))

    def test_page_links_and_redirects_do_not_silently_normalize_controls(self):
        html = PAGE + b"<a href='/a&#x0a;b'>bad</a><a href='/b%00'>bad</a><a href='/b'>good</a>"
        self.assertEqual(public_web.extract(html, URL)["links"], [{"url": "https://example.org/b", "label": "good"}])
        redirect = response("Location: /wrong\tpage", b"")
        redirect.status = 302
        with serve(redirect) as client, self.assertRaises(ValueError):
            public_web.read_url(URL)
        client.getresponse.assert_called_once()

    def test_complete_document_with_and_without_active_cancel_control(self):
        for active in (False, True):
            for headers, data in ((SIZE, PAGE), ("", PAGE), (CHUNKS, CHUNK + b"0\r\n\r\n"),
                                  (CHUNKS, CHUNK + b"0\r\nX-Trace: done\r\n\r\n")):
                with self.subTest(active=active, framing=headers), serve(response(headers, data)) as client, \
                        stop.observe(lambda _: None, lambda: False):
                    if active:
                        stop.begin()
                    self.assertIn(TEXT, public_web.read_url(URL)["evidence"])
                    stop.before_save()
                    client.close.assert_called_once()

    def test_incomplete_or_ambiguous_document_produces_neither_preview_nor_quote(self):
        for headers, body in (("Content-Length: 500", PAGE), (CHUNKS, CHUNK),
                              *((CHUNKS, data) for data in UNFINISHED),
                              (CHUNKS, b"100\r\n" + PAGE), (SIZE + "\r\n" + SIZE, PAGE),
                              (CHUNKS + "\r\n" + SIZE, CHUNK + b"0\r\n\r\n"),
                              ("Content-Length: +61", PAGE), ("Transfer-Encoding: gzip", PAGE),
                              ("Content-Length: -1", PAGE), ("Content-Length: invalid", PAGE),
                              ("Content-Length: 4000000", PAGE)):
            with self.subTest(headers=headers), serve(response(headers, body)) as client, \
                    stop.observe(lambda _: None, lambda: False):
                seen = []
                text, links, saved = research.run(
                    "program RAM", "program RAM", search=lambda _: {"links": [{"url": URL}]},
                    preview=seen.append)
                self.assertEqual((links, saved, seen), ([], [], []))
                self.assertNotIn(TEXT, text)
                self.assertIn("błąd odczytu 1", text)
                client.getresponse.assert_called_once()
                client.close.assert_called_once()

    def test_fragment_boundaries_do_not_break_utf8_extensions_or_trailers(self):
        for split in range(1, len(PAGE)):
            body = b"".join(f'{len(part):04X};name="part;a"\r\n'.encode("ascii") + part + b"\r\n"
                            for part in (PAGE[:split], PAGE[split:]))
            body += b"00;end=true\r\nX-Trace: complete\r\nX-Tag: a\r\nX-Tag: b\r\n\r\n"
            with self.subTest(split=split), response("Transfer-Encoding: Chunked", body) as frame:
                self.assertEqual(public_web.read_body(frame, len(PAGE)), PAGE)
                self.assertTrue(frame.closed)
        with response(CHUNKS, b"0\r\n\r\n") as frame:
            self.assertEqual(public_web.read_body(frame, 0), b"")

    def test_chunk_trailer_limits_and_invalid_sizes(self):
        for data in (b"+a\r\n", b"0xA\r\n", CHUNK + b"0\r\nX:" + b"A" * 16383 + b"\r\n\r\n",
                     CHUNK + b"0\r\n" + b"X: t\r\n" * 100 + b"\r\n",
                     CHUNK + b"0\r\n" + (b"X:" + b"a" * 14000 + b"\r\n") * 5 + b"\r\n"):
            with response(CHUNKS, data) as frame, self.assertRaises(public_web.IncompleteDocument):
                public_web.read_body(frame, len(PAGE))
            self.assertTrue(frame.closed)

    def test_interrupt_and_deadline_also_apply_to_final_chunk_section(self):
        body = CHUNK + b"0\r\nX-Trace: done\r\n\r\n"
        with response(CHUNKS, body) as frame:
            trailer = frame.fp.tell() + len(CHUNK) + 3
            with stop.observe(lambda _: None, lambda: frame.fp.tell() >= trailer):
                stop.begin()
                with self.assertRaises(stop.Cancelled):
                    public_web.read_body(frame, len(PAGE))
            self.assertTrue(frame.closed)
        with response(CHUNKS, body) as frame:
            end = frame.fp.tell() + len(body)
            with patch("public_web.time.monotonic", lambda: 3.0 if frame.fp.tell() == end else 1.0), \
                    self.assertRaises(TimeoutError):
                public_web.read_body(frame, len(PAGE), deadline=2.0)
            self.assertTrue(frame.closed)

    def test_unfinished_response_cannot_displace_a_verified_source(self):
        other = "https://example.net/b"
        for data in UNFINISHED:
            seen = []
            with serve(response(CHUNKS, data), response(CHUNKS, CHUNK + b"0\r\n\r\n")):
                text, links, saved = research.run(
                    "program RAM", "program RAM", search=lambda _: {"links": [{"url": URL}, {"url": other}]},
                    preview=seen.append)
            self.assertEqual(links, [other])
            self.assertEqual([p["url"] for p in saved], [other])
            self.assertEqual([p["url"] for p in seen], [other])
            self.assertIn("niepełna odpowiedź serwera", text)
            self.assertIn("[S1]", text)
            self.assertNotIn("[S2]", text)

    def test_body_deadline_includes_each_streamed_block(self):
        for live in (False, True):
            with stop.observe(lambda _: None, lambda: False):
                if live:
                    stop.begin()
                with response(SIZE, PAGE) as frame, patch(
                        "research_stop059.time.monotonic", side_effect=[1.0, 3.0]):
                    with self.assertRaises(TimeoutError):
                        public_web.read_body(frame, len(PAGE), deadline=2.0)

    def test_cap_with_each_framing(self):
        for headers, data in ((SIZE, PAGE), ("", PAGE), (CHUNKS, CHUNK + b"0\r\n\r\n")):
            with response(headers, data) as frame:
                self.assertEqual(public_web.read_body(frame, len(PAGE)), PAGE)
            with response(headers, data) as frame:
                with self.assertRaisesRegex(ValueError, "przekracza limit"):
                    public_web.read_body(frame, len(PAGE)-1)

    def test_report_per_domain_issue_without_exposing_arbitrary_input(self):
        for error, label in ((public_web.HttpError(403), "HTTP 403"),
                             (socket.gaierror("hidden"), "brak adresu serwera"),
                             (TimeoutError("hidden"), "przekroczony czas odczytu"),
                             (ssl.SSLError("hidden"), "nie udało się potwierdzić połączenia TLS"),
                             (public_web.IncompleteDocument("hidden"), "niepełna odpowiedź serwera"),
                             (ConnectionError("hidden"), "brak połączenia z serwerem"),
                             (ValueError("hidden"), "nie potwierdziłem treści")):
            ok = "https://example.net/b"
            messages, previews = [], []
            def read(url):
                if url == URL:
                    raise error
                return public_web.extract(PAGE, url)
            text, links, _ = research.run(
                "program RAM", "program RAM", search=lambda _: {"links": [{"url": URL}, {"url": ok}]},
                reader=read, progress=messages.append, preview=previews.append)
            reason = f"Nie odczytałem example.org ({label})."
            self.assertIn(reason, messages)
            self.assertIn(reason, text)
            self.assertNotIn("hidden", text + str(messages))
            self.assertNotIn(URL, text)
            self.assertEqual(links, [ok])
            self.assertEqual([p["url"] for p in previews], [ok])

    def test_truncated_refresh_retains_the_original_then_explicit_retry_succeeds(self):
        for headers, body in (("Content-Length: 500", PAGE), *((CHUNKS, data) for data in UNFINISHED)):
            with self.subTest(headers=headers, tail=body[-16:]):
                self.check_refresh(headers, body)

    def check_refresh(self, headers, body):
        old = page_evidence.anchor(public_web.extract(PAGE.replace(b"4 GB", b"2 GB"), URL))
        kept = {"kind": "research", "sources": [URL], "read_sources": [old]}
        with serve(response(headers, body), response(SIZE, PAGE)) as client:
            failed, saved = research_refresh054.run(kept, 1)
            self.assertIs(saved, kept)
            self.assertNotIn("4 GB", failed)
            self.assertIn("Zachowuję poprzednie fragmenty", failed)
            client.getresponse.assert_called_once()
            answer, fresh = research_refresh054.run(saved, 1)
            self.assertIn("4 GB", answer)
            self.assertIn(TEXT, fresh["excerpts"])
            self.assertNotIn(TEXT, old["excerpts"])
            self.assertEqual(client.getresponse.call_count, 2)
            self.assertEqual(client.close.call_count, 2)


if __name__ == "__main__":
    unittest.main()
