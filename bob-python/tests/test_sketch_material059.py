"""Generate verified PBR maps using the colour and roughness of a real local draft."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
from local_blender059 import current, plan
from material_chat059 import Invalid, describe, verified
from pbr_verify054 import read_latest
from sketch_edit059 import edit
from sketch_material059 import request, recipe, generate, EMPTY, INVALID, MISSING, SOLID, ROUGH
from sketch_preview059 import latest
from template_preset import parse
from test_photo_reopen054 import NoModel


class TestSketchMaterial(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        state = State(Workspace(self.root), Memory(":memory:"), NoModel())
        self.addCleanup(state.m.db.close)
        state.creative.root = self.root / "jobs"
        state.materials.root = self.root / "materials"
        self.chat = state.chat

    def test_control_selection(self):
        self.assertEqual(request("Stwórz mi materiał PBR dla szkicu 3D."), (1, ""))
        self.assertEqual(request("Przygotuj teksturę PBR z drugiego materiału ostatniego szkicu 3D!"), (2, ""))
        self.assertEqual(request("Wygeneruj mapy PBR z materiału nr 3 szkicu 3D 1024"), (3, "1024"))
        for text in ("Stwórz teksturę PBR metalu", "Pokaż ostatni materiał PBR na szkicu 3D",
                     "Zmień materiał szkicu 3D na drewno", "Zrób zdjęcie szkicu 3D"):
            self.assertIsNone(request(text))
        self.assertEqual(generate(self.chat, (1, ""))["answer"], EMPTY)
        original = parse("Wymodeluj drewnianą zieloną latarnię")
        plan(self.chat, original, "Latarnia")
        main = recipe(self.chat, (1, ""))
        self.assertEqual((main["kind"], main["resolution"], main["seed"], main["scale"], main["roughness"]),
                         ("wood", 256, 1234, 3, .72))
        self.assertIn("Kolor #45AA6F", describe(main))
        second = recipe(self.chat, (2, ""))
        self.assertEqual(second["kind"], "metal")
        self.assertIn("Kolor #76797C, szorstkość 45%", describe(second))
        for index, expected in ((0, MISSING), (3, SOLID), (4, MISSING)):
            self.assertEqual(generate(self.chat, (index, ""))["answer"], expected)
        for controls in ("metal", "kolor zielony i kolor czarny", "własny napis", "4k", "256x512", "skala 20"):
            with self.assertRaises(Invalid):
                recipe(self.chat, (1, controls))
        self.assertFalse((self.root / "materials").exists())
        self.assertEqual(current(self.chat, latest(self.chat.db))["recipe"], original)

    def test_explicit_overrides_and_unsupported_roughness(self):
        original = parse("Wymodeluj drewnianą ławkę")
        original["materials"][0]["roughness"] = .08
        plan(self.chat, original, "Ławka")
        self.assertEqual(generate(self.chat, (1, ""))["answer"], ROUGH)
        source = request("Zrób teksturę PBR do szkicu 3D, kolor #A517B6, szorstkość 28%, skala 5, ziarno 17 i 512 px")
        modified = recipe(self.chat, source)
        self.assertIn("512×512. Kolor #A517B6, szorstkość 28%, skala 5, ziarno 17.", describe(modified))
        self.assertEqual(current(self.chat, latest(self.chat.db))["recipe"], original)

    def test_verified_maps_and_unchanged_recipe(self):
        chat = self.chat
        plan(chat, parse("Wymodeluj drewnianą szafkę"), "Szafka")
        edit(chat, ("kolor", "#111907"))
        anchor = latest(chat.db)
        source = current(chat, anchor)["recipe"]
        with patch.object(chat.s.creative, "render") as engine, patch.object(chat, "stage") as remote:
            answer = generate(chat, request("Zrób teksturę PBR z pierwszego materiału szkicu 3D"))
            self.assertIn("Kolor #111907, szorstkość 72%", answer["answer"])
            self.assertIn("Podstawą był materiał nr 1", answer["answer"])
            self.assertEqual(read_latest(chat.db)[:3], (256, False, 4))
            self.assertEqual(verified(chat.db), recipe(chat, (1, "")))
            self.assertEqual(latest(chat.db), anchor)
            self.assertEqual(current(chat, anchor)["recipe"], source)
            self.assertEqual(chat.db.execute("SELECT COUNT(archive) FROM chat_media").fetchone()[0], 1)
            engine.assert_not_called()
            remote.assert_not_called()
        saved = chat.s.creative._job(anchor["job"]) / "recipe.json"
        saved.write_text(json.dumps({}), encoding="utf-8")
        self.assertEqual(generate(chat, (1, ""))["answer"], INVALID)
        chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
        self.assertEqual(generate(chat, (1, ""))["answer"], EMPTY)
        self.assertEqual(chat.db.execute("SELECT COUNT(archive) FROM chat_media").fetchone()[0], 1)
