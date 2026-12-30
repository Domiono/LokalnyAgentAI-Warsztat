"""Small offline CPU render and the lifecycle of the approved recipe in chat."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
from local_blender059 import current, plan
from png_alpha056 import decode
from sketch_preview059 import EMPTY, INVALID, latest, preview, request
from sketch_renderer059 import SIZE, render
from template_preset import parse
from test_photo_reopen054 import NoModel


def layered():
    recipe = parse("Wymodeluj szafkę")
    recipe["parts"] = recipe["parts"][:2]
    for i, part in enumerate(recipe["parts"]):
        material = recipe["materials"][i]
        material.update(color=[1-i, 0, i], texture="solid", metallic=0)
        part.update(material=material["id"], position=[0, .4*i-.2, .3], size=[.4, .2, .5])
    return recipe


class TestSketch(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        state = State(Workspace(self.root), Memory(":memory:"), NoModel())
        self.addCleanup(state.m.db.close)
        state.creative.root = self.root / "jobs"
        self.chat = state.chat

    def test_explicit_views(self):
        self.assertEqual(request("Pokaż ostatni szkic 3D"), "studio")
        self.assertEqual(request("Wyświetl  szkic 3D z lewej strony!"), "left")
        self.assertEqual(request("Pokaż mi ostatni szkic 3D z góry."), "top")
        for text in ("Wygeneruj szkic 3D", "Pokaż ostatni model 3D",
                     "Pokaż szkic", "Pokaż szkic 3D i zapisz", "Pokaż szkic 3D z dołu"):
            self.assertIsNone(request(text))

    def test_depth_and_rotation(self):
        recipe = layered()
        for view, near in (("front", 0), ("back", 2)):
            w, h, stride, pixels, _, _ = decode(render(recipe, view))
            self.assertEqual((w, h, stride), (SIZE, SIZE, 3))
            center = 3*(w*(h//2)+w//2)
            self.assertGreater(pixels[center+near] - pixels[center+2-near], 80)
        recipe["parts"][0]["rotation"] = [float("nan"), 0, 0]
        with self.assertRaises(ValueError):
            render(recipe)

    def test_same_recipe_can_still_be_rendered(self):
        recipe = parse("Wymodeluj lokalnie drewnianą ławkę 2x0,6x0,8 m")
        plan(self.chat, recipe, "Szkic")
        anchor = self.chat.last_anchor()
        self.chat.add("user", "Pokaż szkic 3D")
        with patch.object(self.chat.s.creative, "render") as engine, patch.object(self.chat, "stage") as remote:
            for _ in range(2):
                response = preview(self.chat, "studio")
                self.assertIn("Szkic 3D z ukosa", response["answer"])
                self.assertEqual(self.chat.last_anchor(), anchor)
                self.assertEqual(current(self.chat, anchor)["recipe"], recipe)
            engine.assert_not_called()
            remote.assert_not_called()
        self.assertEqual(self.chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0], 1)
        self.assertEqual(self.chat.db.execute("SELECT COUNT(*) FROM chat_media_refs").fetchone()[0], 1)
        self.assertFalse(any((self.root / "jobs").glob("*/output")))

    def test_stale_draft_and_context_reset(self):
        self.assertEqual(preview(self.chat, "top")["answer"], EMPTY)
        plan(self.chat, layered(), "Pierwszy")
        plan(self.chat, parse("Wymodeluj słupek"), "Drugi")
        active = latest(self.chat.db)
        (self.chat.s.creative._job(active["job"]) / "recipe.json").write_text("{}", encoding="utf-8")
        self.assertEqual(preview(self.chat, "right")["answer"], INVALID)
        self.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
        self.assertEqual(preview(self.chat, "left")["answer"], EMPTY)
