import io
import json
import socket
import sqlite3
import unittest
from unittest.mock import patch

import docs_lookup059
import public_web
import research
import research_more054
import research_resume054 as resume
import research_refresh054 as refresh
import research_stop059 as stop


A, B = "https://example.org/a", "https://example.org/b"
HTML = b"<p>Program wymaga co najmniej 4 GB wolnej pamieci RAM.</p>"


def search(query):
    return {"links": [{"url": A}, {"url": B}]}


class ResearchStop(unittest.TestCase):
    def test_disconnect_probe_does_not_consume_or_close_the_connection(self):
        local, peer = socket.socketpair()
        with local, peer:
            self.assertFalse(stop.closed(local))
            peer.sendall(b"x")
            self.assertFalse(stop.closed(local))
            self.assertEqual(local.recv(1), b"x")
            peer.shutdown(socket.SHUT_WR)
            local.settimeout(1)
            self.assertEqual(local.recv(1), b"")
            self.assertTrue(stop.closed(local))
        self.assertTrue(stop.closed(local))

    def test_no_control_for_non_research_or_after_saved_result(self):
        events = []
        disconnected = True
        with stop.observe(events.append, lambda: disconnected):
            stop.check()
            stop.before_save()
            self.assertEqual(events, [])
            disconnected = False
            stop.begin()
            stop.begin()
            stop.before_save()
            disconnected = True
            stop.check()
        self.assertEqual(events, [{"research_active": True}, {"research_active": False}])
        stop.check()

    def test_disconnect_before_search_cannot_start_network(self):
        with stop.observe(lambda _: None, lambda: True):
            with self.assertRaises(stop.Cancelled):
                research.run("program RAM", "program RAM", search=lambda _: self.fail("search called"))
            with self.assertRaises(stop.Cancelled):
                public_web.pinned_ip("example.org")
        stop.check()

    def test_no_preview_from_interrupted_read_or_following_pages(self):
        for stop_at in (1, 2):
            reads, previews = [], []
            def read(url):
                reads.append(url)
                return public_web.extract(HTML, url)
            with stop.observe(lambda _: None, lambda: len(reads) == stop_at):
                with self.assertRaises(stop.Cancelled):
                    research.run("program RAM", "program RAM", search, read, preview=previews.append)
            self.assertEqual(reads, [A, B][:stop_at])
            self.assertEqual(len(previews), stop_at - 1)

    def test_stop_after_first_preview_does_not_request_next_page(self):
        reads, previews = [], []
        def read(url):
            reads.append(url)
            return public_web.extract(HTML, url)
        with stop.observe(lambda _: None, lambda: bool(previews)):
            with self.assertRaises(stop.Cancelled):
                research.run("program RAM", "program RAM", search, read, preview=previews.append)
        self.assertEqual(reads, [A])
        self.assertEqual(len(previews), 1)
        with stop.observe(lambda _: None, lambda: False):
            _, links, _ = research.run("program RAM", "program RAM", search, read)
            stop.before_save()
        self.assertEqual(links, [A, B])
        self.assertEqual(reads, [A, A, B])

    def test_cancel_between_lookup_and_signature(self):
        item = docs_lookup059.request("Co oznacza błąd KeyError w Pythonie?")
        reads = []
        def read(url):
            reads.append(url)
            return public_web.extract(HTML, url)
        with stop.observe(lambda _: None, lambda: bool(reads)):
            with self.assertRaises(stop.Cancelled):
                docs_lookup059.run(item, reader=read)
        self.assertEqual(len(reads), 1)

    def test_cancel_before_commit_cannot_be_undone_by_another_click(self):
        events = []
        disconnected = False
        with stop.observe(events.append, lambda: disconnected):
            stop.begin()
            disconnected = True
            with self.assertRaises(stop.Cancelled):
                stop.before_save()
            disconnected = False
            with self.assertRaises(stop.Cancelled):
                stop.before_save()
        self.assertEqual(events, [{"research_active": True}])

    def test_cancel_between_bounded_blocks(self):
        source = b"x" * 100000
        buf = io.BytesIO(source)
        with stop.observe(lambda _: None, lambda: buf.tell() > 0):
            stop.begin()
            with self.assertRaises(stop.Cancelled):
                stop.read(buf, len(source))
        self.assertEqual(buf.tell(), 65536)
        with stop.observe(lambda _: None, lambda: False):
            stop.begin()
            self.assertEqual(stop.read(io.BytesIO(source), 75000), source[:75000])
            self.assertEqual(stop.read(io.BytesIO(source), len(source) + 1), source)

    def test_parser_observes_disconnect_inside_a_large_document(self):
        disconnected = False
        with stop.observe(lambda _: None, lambda: disconnected):
            stop.begin()
            reader = public_web.Reader()
            reader.feed("<main>" + "<p>Earlier text.</p>" * 64)
            disconnected = True
            with self.assertRaises(stop.Cancelled):
                reader.feed("<p>More input data.</p>" * 4096 + "</main>")
            self.assertLessEqual(reader.tags_since_check, 128)
        stop.check()

    def test_two_large_reads_keep_only_the_selected_evidence(self):
        filler = b"<p>Another entry about a separate subject with unrelated facts.</p>" * 3600
        calls, prior = [], []
        def read(url):
            calls.append(url)
            exact = HTML.replace(b"co najmniej ", b"")
            text = exact if url == A else exact.replace(b"4 GB", b"8 GB")
            return public_web.extract(b"<main>" + text + filler + b"</main>", url)
        for _ in range(2):
            with stop.observe(lambda _: None, lambda: False):
                answer, links, rows = research.run("program RAM", "program RAM", search, read)
                stop.before_save()
            self.assertIn("[S1] 4 GB, [S2] 8 GB", answer)
            anchor = research_more054.anchor("program RAM", links, rows)
            self.assertLess(len(json.dumps(anchor).encode()), 10000)
            self.assertEqual(links, [A, B])
            self.assertTrue(all(len(item["excerpts"]) <= 32 for item in rows))
            prior.append(anchor)
        self.assertEqual(calls, [A, B, A, B])
        self.assertEqual([item["sources"] for item in prior], [[A, B], [A, B]])

    def _saved_pair(self):
        _, links, rows = research.run(
            "program RAM", "program RAM", search, lambda url: public_web.extract(HTML, url))
        return research_more054.anchor("program RAM", links, rows)

    def test_explicit_recovery_after_offline_failure_never_crosses_reset(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("CREATE TABLE chat_messages(id INTEGER PRIMARY KEY,role TEXT,context_reset INTEGER);"
                         "CREATE TABLE chat_anchors(message_id INTEGER,detail TEXT);")
        def add(anchor=None, reset=False):
            index = db.execute("INSERT INTO chat_messages(role,context_reset) VALUES('assistant',?)", (reset,)).lastrowid
            if anchor:
                db.execute("INSERT INTO chat_anchors VALUES(?,?)", (index, json.dumps(anchor)))

        self.assertTrue(resume.requested("Wróć do ostatnich potwierdzonych źródeł."))
        self.assertTrue(resume.confirmed_only("Pokaz ostatnie potwierdzone zrodla"))
        self.assertFalse(resume.confirmed_only("Wróć do ostatniego wyszukiwania"))
        self.assertFalse(resume.requested("Nie pokazuj ostatnich potwierdzonych źródeł"))
        add(self._saved_pair())
        empty = research_more054.anchor("inna dziedzina", [], [])
        add(empty)
        self.assertEqual(resume.latest(db), (None, None))
        with patch("public_web.read_url", side_effect=AssertionError("network")):
            text, kept = resume.latest(db, True)
        self.assertIn("mogą dotyczyć innego pytania", text)
        self.assertIn("Bez ponownego wyszukiwania", text)
        self.assertNotIn("inna dziedzina", text)
        self.assertEqual(kept["sources"], [A, B])
        broken = dict(empty)
        del broken["read_sources"]
        add(broken)
        self.assertEqual(resume.latest(db, True), (None, None))
        add(self._saved_pair())
        for _ in range(40):
            add()
        self.assertEqual(resume.latest(db, True), (None, None))
        add(self._saved_pair())
        add(reset=True)
        add(empty)
        self.assertEqual(resume.latest(db, True), (None, None))

    def test_refresh_requires_actual_body_and_same_url(self):
        old = self._saved_pair()
        for body, url in ((b"<title>Maintenance</title>", A), (HTML, B)):
            text, kept = refresh.run(old, 1, lambda _: public_web.extract(body, url))
            self.assertIs(kept, old)
            self.assertIn("Zachowuję poprzednie fragmenty", text)
            self.assertNotIn("Nowy:", text)

    def test_refresh_cancel_and_then_explicit_retry(self):
        events, calls = [], []
        old = self._saved_pair()
        original = json.dumps(old)
        fresh = public_web.extract(HTML.replace(b"4 GB", b"9 GB"), A)
        def read(url):
            calls.append(url)
            return fresh
        with stop.observe(events.append, lambda: bool(calls)):
            with self.assertRaises(stop.Cancelled):
                refresh.run(old, 1, read)
        self.assertEqual(events, [{"research_active": True}])
        self.assertEqual(calls, [A])
        self.assertEqual(json.dumps(old), original)
        with stop.observe(events.append, lambda: False):
            text, saved = refresh.run(old, 1, read)
            stop.before_save()
        self.assertIn("9 GB", text)
        self.assertEqual(saved["kind"], "web")
        self.assertEqual(json.dumps(old), original)
        self.assertEqual(calls, [A, A])
        self.assertEqual(events[-1], {"research_active": False})

    def test_stop_before_fallback_runs_no_second_search(self):
        disconnected = False
        def unavailable(_):
            nonlocal disconnected
            disconnected = True
            raise OSError("synthetic outage")
        with stop.observe(lambda _: None, lambda: disconnected), patch(
                "docs_discovery.search", side_effect=unavailable), patch(
                "web_search.search", side_effect=AssertionError("unexpected fallback")):
            with self.assertRaises(stop.Cancelled):
                research.run("Python json", "Python json")


if __name__ == "__main__":
    unittest.main()
