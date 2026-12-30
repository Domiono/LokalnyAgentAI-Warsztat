"""A four-map preview is local, repeatable and isolated from editing the draft."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
from local_blender059 import current, plan
from material_chat059 import generate
from pbr_verify054 import EMPTY as NO_MAPS, INVALID as BAD_MAPS, read_latest
from sketch_map059 import Surface, preview, request
from sketch_preview059 import EMPTY, INVALID, latest
from sketch_renderer059 import render
from template_preset import parse
from test_photo_reopen054 import NoModel


class TestSketchMap(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        state = State(Workspace(self.root), Memory(":memory:"), NoModel())
        self.addCleanup(state.m.db.close)
        state.creative.root = self.root / "jobs"
        state.materials.root = self.root / "materials"
        self.chat = state.chat

    def test_scoped_command(self):
        self.assertEqual(request("Pokaż ostatni szkic 3D z materiałem PBR"), "studio")
        self.assertEqual(request("Wyświetl  materiał PBR na ostatnim szkicu 3D z przodu!"), "front")
        self.assertEqual(request("Pokaż mi ostatni materiał PBR na szkicu 3D z prawej strony"), "right")
        for text in ("Pokaż materiał PBR na kuli", "Pokaż szkic 3D z prawej",
                     "Zapisz szkic 3D z materiałem PBR", "Pokaż materiał PBR na szkicu 3D i zapisz"):
            self.assertIsNone(request(text))

    def test_saved_preview_does_not_change_the_sources(self):
        chat = self.chat
        recipe = parse("Wymodeluj drewnianą donicę")
        self.assertEqual(preview(chat, "studio")["answer"], EMPTY)
        plan(chat, recipe, "Donica")
        draft = latest(chat.db)
        self.assertEqual(preview(chat, "studio")["answer"], NO_MAPS)
        generate(chat, "256 #aa6134 szorstkość 45% skala 4 ziarno 512", "brick")
        before = chat.db.execute("SELECT archive FROM chat_media WHERE archive IS NOT NULL").fetchone()[0]
        with patch.object(chat.s.creative, "render") as engine, patch.object(chat.s.materials, "render") as maps, \
                patch.object(chat, "stage") as remote:
            for _ in range(2):
                response = preview(chat, "front")
                self.assertIn("Na szkicu z przodu widzisz materiał PBR „cegła”", response["answer"])
                self.assertEqual(chat.last_anchor()["kind"], "sketch_pbr")
                self.assertEqual(latest(chat.db), draft)
                self.assertEqual(current(chat, draft)["recipe"], recipe)
            engine.assert_not_called()
            maps.assert_not_called()
            remote.assert_not_called()
        self.assertEqual(chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0], 2)
        self.assertEqual(chat.db.execute("SELECT COUNT(*) FROM chat_media_refs").fetchone()[0], 1)
        self.assertEqual(chat.db.execute("SELECT archive FROM chat_media WHERE archive IS NOT NULL").fetchall(),
                         [(before,)])
        chat.db.execute("UPDATE chat_media SET archive=? WHERE archive IS NOT NULL", (b"damaged",))
        self.assertEqual(preview(chat, "studio")["answer"], BAD_MAPS)
        (chat.s.creative._job(draft["job"]) / "recipe.json").write_text("{}", encoding="utf-8")
        self.assertEqual(preview(chat, "studio")["answer"], INVALID)
        chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
        self.assertEqual(preview(chat, "studio")["answer"], EMPTY)

    def test_each_map_influences_lighting(self):
        recipe = parse("Wymodeluj stołek")
        generate(self.chat, "256 ziarno 42", "metal")
        n, metal, seams, maps = read_latest(self.chat.db, retain=True)
        self.assertTrue(metal and seams == 4)
        baseline = render(recipe, "studio", Surface("metal", n, maps))
        for i in range(4):
            variant = list(maps)
            variant[i] = bytes(len(variant[i]))
            self.assertNotEqual(render(recipe, "studio", Surface("metal", n, variant)), baseline, i)
        self.assertNotEqual(render(recipe), baseline)
