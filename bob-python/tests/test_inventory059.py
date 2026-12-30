"""Offline regression for streamed Sphinx indexes. No queries leave the test."""
from email.utils import formatdate
import time
import unittest
from unittest.mock import patch
import zlib

import docs_discovery as docs
import public_web
import research_stop059 as stop


ROOT = "https://docs.example.org/en/"
HEADER = (b"# Sphinx inventory version 2\n# Project: example\n# Version: 1\n"
          b"# The remainder of this file is compressed using zlib.\n")
BEGIN = "guide std:doc -1 guide.html#start "
ROW = BEGIN + "Łódź glTF model"
OTHER = "export std:label -1 guide.html#further Export textures"
FINAL = "last std:doc -1 last.html -"


def encoded(text):
    return HEADER + zlib.compress(text.encode("utf-8"))


class StreamingInventory(unittest.TestCase):
    def setUp(self):
        docs._CACHE.clear()
        self.addCleanup(docs._CACHE.clear)

    def test_utf8_newlines_distinct_labels_and_first_entry_preserved(self):
        # Put the two bytes of Ł into different decompression blocks.
        raw = encoded("x" * (65534-len(BEGIN)) + "\n" + ROW + "\r\n" + OTHER + "\r" +
                      ROW.replace("Łódź", "wrong") + "\n" +
                      "outside std:doc -1 ../other.html Different root\n" + FINAL)
        records = docs.inventory(ROOT, raw)
        self.assertEqual([x["name"] for x in records], ["guide", "export", "last"])
        self.assertEqual(records[0]["label"], "Łódź glTF model")
        self.assertEqual(records[1]["url"], ROOT + "guide.html")
        self.assertEqual(records[2]["label"], "last")
        self.assertEqual(docs.inventory(ROOT+"new/", raw)[0]["url"], ROOT + "new/guide.html")

    def test_oversized_record_and_line_count_limit(self):
        self.assertEqual(docs.inventory(ROOT, encoded(ROW + "x" * 150000 + "\n" + FINAL))[0]["name"], "last")
        valid = encoded("\n" * 99999 + ROW + "\n" + FINAL)
        self.assertEqual([x["name"] for x in docs.inventory(ROOT, valid)], ["guide"])
        broken = valid[:-1] + bytes([valid[-1] ^ 1])
        for raw in (broken, valid[:-4], valid + b"extra", valid.replace(b"# Project", b"x" * 1001)):
            with self.assertRaises((ValueError, zlib.error)):
                docs.cache_put(ROOT, raw, 30)
            self.assertIsNone(docs.cache_get(ROOT))

    def test_uncompressed_budget_still_applies_after_line_limit(self):
        z = zlib.compressobj()
        packed = z.compress((ROW+"\n").encode() + b"\n" * 100000)
        for _ in range(12):
            packed += z.compress(b"x" * (1024*1024))
        with self.assertRaises(ValueError):
            docs.inventory(ROOT, HEADER + packed + z.flush())

    def test_abort_during_decode_cannot_store_or_visit_another_root(self):
        checks, calls = [], []
        raw = encoded(ROW + "\n" + "x" * 500000)
        def disconnected():
            checks.append(1)
            return len(checks) >= 6
        with stop.observe(lambda _: None, disconnected):
            stop.begin()
            with self.assertRaises(stop.Cancelled):
                docs.search("Blender Godot glTF", lambda root: (calls.append(root) or (root, raw)))
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(checks), 6)
        self.assertIsNone(docs.cache_get(calls[0]))

    def test_cacheable_response_is_parsed_once_and_only_compressed_bytes_survive(self):
        raw = encoded(ROW)
        root = "https://docs.python.org/3/"
        with patch.object(public_web, "PinnedHTTPS") as connection, \
                patch.object(public_web, "pinned_ip", return_value="192.0.2.1"), \
                patch.object(docs, "inventory", wraps=docs.inventory) as parse:
            response = connection.return_value.getresponse.return_value
            response.status = 200
            response.getheader.side_effect = lambda name, default=None: default
            response.headers.get_all.side_effect = lambda name: {
                "Cache-Control": ["public, max-age=300"],
                "Date": [formatdate(time.time(), usegmt=True)]}.get(name, [])
            response.read1.side_effect = [raw, b""]
            first = docs.search("Python glTF model")
            self.assertEqual(parse.call_count, 1)
            self.assertEqual(first["links"][0]["url"], root + "guide.html")
            self.assertEqual(docs.cache_get(root), raw)
            self.assertEqual(docs.search("Python glTF model"), first)
            self.assertEqual(parse.call_count, 2)
            connection.assert_called_once()


if __name__ == "__main__":
    unittest.main()
