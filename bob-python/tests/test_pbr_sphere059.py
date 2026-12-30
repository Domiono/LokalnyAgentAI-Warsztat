"""Use the stored maps with no network, remote model or regenerated source."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
from pbr_sphere059 import request, preview, SIZE
from pbr_verify054 import EMPTY, INVALID, latest, read_latest
from png_alpha056 import decode
from test_photo_reopen054 import NoModel


class TestSphere(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        state = State(Workspace(self.root), Memory(":memory:"), NoModel())
        self.addCleanup(state.m.db.close)
        state.materials.root = self.root / "materials"
        self.chat = state.chat

    def test_command_is_explicit(self):
        self.assertEqual(request("Pokaż ostatni materiał PBR na kuli"), "lewej")
        self.assertEqual(request("Pokaz teksture na sferze ze swiatlem z prawej!"), "prawej")
        self.assertEqual(request("Wyświetl mi mapy PBR na kuli z lewej strony."), "lewej")
        for text in ("Jak zrobić kulę?", "Pokaż zdjęcie kuli", "Sprawdź ostatni materiał PBR",
                     "Zrób materiał do gry", "Pokaż materiał PBR na kuli i wyślij"):
            self.assertIsNone(request(text))

    def test_reuse_saved_maps_and_reset(self):
        db = self.chat.db
        self.assertEqual(preview(self.chat, "lewej")["answer"], EMPTY)
        self.chat.send("Zrob teksture PBR metalu 256")
        original = db.execute("SELECT message_id,archive FROM chat_media").fetchone()
        self.assertIsNotNone(original)
        self.assertIn("4/4", latest(db))
        with patch.object(self.chat.s.materials, "render", side_effect=AssertionError("regenerated")):
            for side, direction in (("lewej", 1), ("prawej", -1)):
                self.assertIn("Światło z " + side, preview(self.chat, side)["answer"])
                blob = db.execute("SELECT png FROM chat_media ORDER BY message_id DESC LIMIT 1").fetchone()[0]
                w, h, c, data, _, _ = decode(blob)
                self.assertEqual((w, h, c), (SIZE, SIZE, 3))

                def brightness(x):
                    return sum(data[3*(y*w+i)+1] for y in range(74, 146) for i in range(x-25, x+25))

                self.assertGreater((brightness(80)-brightness(240))*direction, 20 * 72 * 50)
                self.assertEqual(db.execute("SELECT message_id,archive FROM chat_media "
                                            "WHERE archive IS NOT NULL").fetchall(), [original])
        self.assertEqual(len(list((self.root / "materials").iterdir())), 1)
        self.assertIn("4/4", latest(db))
        db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
        self.assertIsNone(read_latest(db))
        self.assertEqual(preview(self.chat, "prawej")["answer"], EMPTY)

    def test_corruption_stops_at_latest_material(self):
        self.chat.send("Zrob teksture PBR drewna 256")
        db = self.chat.db
        mid = self.chat.add("assistant", "przerwany materiał")
        db.execute("INSERT INTO chat_anchors VALUES(?,?)", (mid, '{"kind":"material"}'))
        self.assertEqual(latest(db), INVALID)
        self.assertEqual(preview(self.chat, "lewej")["answer"], INVALID)
        self.assertEqual(db.execute("SELECT count(*) FROM chat_media").fetchone()[0], 1)
