"""Named parameters are independent. Edits require the original, verified result."""
from pathlib import Path
import tempfile
import unittest

from agent import Memory, Workspace
from gui import State
from material_chat059 import Invalid, change, describe, generate, parse, revise
from test_photo_reopen054 import NoModel


class TestMaterialChat(unittest.TestCase):
    def test_explicit_parameters(self):
        recipe = parse("Zrób materiał PBR drewna 256, kolor #8C552D, szorstkość 0,65, skala 4, ziarno 1024", "wood")
        self.assertEqual(recipe["seed"], 1024)
        self.assertEqual(recipe["resolution"], 256)
        self.assertEqual(recipe["roughness"], .65)
        self.assertEqual(recipe["scale"], 4)
        self.assertIn("Wygenerowałem cztery mapy materiału PBR „drewno” 256×256.", describe(recipe))
        self.assertIn("Kolor #8C552D, szorstkość 65%, skala 4, ziarno 1024", describe(recipe))
        recipe = parse("Wygeneruj teksturę w kolorze brązowym o szorstkości 45%, skali 2, ziarnie 11 "
                       "i rozdzielczości 512x512 px", "stone")
        self.assertIn("512×512. Kolor #87502F, szorstkość 45%, skala 2, ziarno 11", describe(recipe))
        self.assertEqual(parse("Zrób materiał PBR ziarno 256", "metal")["resolution"], 512)
        self.assertEqual(parse("Zrób materiał #123499 256", "metal")["resolution"], 256)
        self.assertIn("100%", describe(parse("szorstkość 100%", "fabric")))
        self.assertEqual(change("Zmień kolor ostatniej tekstury na #123456."), ("color", "#123456"))
        self.assertIsNone(change("Zmień kolor materiału w pliku shader.gd"))
        self.assertIsNone(change("Zmień kolor w CSS na zielony"))

    def test_out_of_range_or_conflicting_fields(self):
        for value in ("kolor #abc", "kolor lazurowy", "skala 0", "skala 2.5", "skala 9",
                      "szorstkość 0,09", "szorstkość 200%", "szorstkość 2", "seed -1",
                      "ziarno 2147483648", "kolor #123456 #001122", "seed 1 ziarno 2",
                      "256 512", "tekstura 512x256", "4K", "rozdzielczość 2048"):
            with self.subTest(value=value), self.assertRaises(Invalid):
                parse(value, "brick")

    def test_followup_preserves_other_parameters(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = State(Workspace(tmp), Memory(":memory:"), NoModel())
            self.addCleanup(state.m.db.close)
            state.materials.root = Path(tmp)/"materials"
            db = state.chat.db
            with self.assertRaises(Invalid):
                revise(db, ("color", "#123456"))
            generate(state.chat, "256 #aa6134 szorstkość 45% skala 4 ziarno 512", "wood")
            original = db.execute("SELECT archive FROM chat_media").fetchone()[0]
            state.chat.add("user", "Pokaż materiał")
            state.chat.add("assistant", "podgląd")
            for name, value, expected in (("resolution", "512", 512), ("seed", "0", 0),
                                          ("roughness", "0,75", .75), ("scale", "6", 6)):
                recipe = revise(db, (name, value))
                self.assertEqual(recipe[name], expected)
                self.assertIn("#AA6134", describe(recipe))
                if name != "resolution":
                    self.assertEqual(recipe["resolution"], 256)
                if name != "seed":
                    self.assertEqual(recipe["seed"], 512)
            self.assertEqual(db.execute("SELECT archive FROM chat_media").fetchone()[0], original)
            db.execute("UPDATE chat_media SET archive=NULL")
            with self.assertRaises(Invalid):
                revise(db, ("seed", "5"))
