"""Revisions retain original local drafts, verified PBR recipes and custom geometry."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
from local_blender059 import current, plan
from material_chat059 import Invalid, generate, NO_MATERIAL
from sketch_edit059 import (request, specification, revise, edit, BAD_SIZE, BAD_SURFACE,
                            CUSTOM, SAME, EMPTY, INVALID)
from sketch_preview059 import latest
from template_preset import parse
from test_photo_reopen054 import NoModel


class TestSketchEdit(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        state = State(Workspace(self.root), Memory(":memory:"), NoModel())
        self.addCleanup(state.m.db.close)
        state.creative.root = self.root / "jobs"
        state.materials.root = self.root / "materials"
        self.chat = state.chat

    def test_command_is_specific(self):
        self.assertEqual(request("Zmień mi szerokość ostatniego szkicu 3D na 160 cm!"), ("szerokosc", "160 cm"))
        self.assertEqual(request("Ustaw barwę szkicu 3D na #A107FE."), ("barwe", "#a107fe"))
        self.assertEqual(request("Przenieś kolor ostatniego materiału PBR na szkic 3D"), ("pbr", ""))
        for text in ("Zmień kolor CSS na biały", "Zmień materiał w pliku .gd",
                     "Zmień wymiary stołu na 2x1x1 m", "Zmień kolor ostatniego materiału PBR na czerwony"):
            self.assertIsNone(request(text))

    def test_complete_reconstruction_and_dimensions(self):
        for kind in ("ławkę", "stołek", "stół", "skrzynię", "donicę", "słupek", "latarnię",
                     "ogrodzenie", "szafkę"):
            for size in ("", " 12x12x15 cm", " 12x5x8 m"):
                with self.subTest(kind=kind, size=size):
                    original = parse("Wymodeluj " + kind + size)
                    stored = deepcopy(original)
                    recipe, answer = revise(original, request("Zmień wymiary szkicu 3D na 135x52x70 cm"))
                    self.assertIn("135 × 52 × 70 cm", answer)
                    self.assertEqual(recipe["materials"], original["materials"])
                    self.assertEqual(original, stored)
                    for text in ("szerokość szkicu 3D na 1275 mm", "głębokość szkicu 3D na 0,633 m",
                                 "wysokość szkicu 3D na 75,85 cm"):
                        recipe, answer = revise(recipe, request("Ustaw " + text))
                    self.assertIn("127,5 × 63,3 × 75,85 cm", answer)
                    self.assertEqual(specification(recipe)["height"], .7585)
                    self.assertEqual(original, stored)

    def test_color_surface_and_refusal(self):
        original = parse("Wymodeluj zieloną ławkę")
        for text, expected in (("kolor szkicu 3D na zielony", SAME), ("materiał szkicu 3D na szkło", BAD_SURFACE),
                               ("wymiary szkicu 3D na 2x3m", BAD_SIZE), ("wysokość szkicu 3D na 14 cm", BAD_SIZE),
                               ("głębokość szkicu 3D na 6m", BAD_SIZE), ("szerokość szkicu 3D na 1 m 2 m", BAD_SIZE)):
            with self.assertRaises(Invalid) as failure:
                revise(original, request("Zmień " + text))
            self.assertEqual(str(failure.exception), expected)
        for value in ("#00A411", "#FFBB03", "#000000", "#FFFFFF", "#090A0B"):
            updated, answer = revise(original, request("Zmień kolor szkicu 3D na " + value))
            self.assertIn(value, answer)
            self.assertEqual(updated["parts"], original["parts"])
            self.assertEqual(updated["materials"][1:], original["materials"][1:])
        for name, surface in (("metal", "metal"), ("kamień", "stone"), ("tkaninę", "fabric")):
            updated, _ = revise(original, request("Zmień materiał szkicu 3D na " + name))
            material = updated["materials"][0]
            self.assertEqual(material["texture"], surface)
            self.assertEqual(material["metallic"], .65 if surface == "metal" else 0)
            self.assertEqual(material["color"], original["materials"][0]["color"])

    def test_custom_geometry_is_never_replaced(self):
        recipe = parse("Wymodeluj szafkę")
        for section, key, value in (("parts", "bevel", 0), ("parts", "rotation", [0, 0, 15]),
                                   ("materials", "roughness", .333)):
            candidate = deepcopy(recipe)
            candidate[section][0][key] = value
            plan(self.chat, candidate, "Indywidualny")
            old = latest(self.chat.db)
            self.assertEqual(edit(self.chat, ("kolor", "czarny"))["answer"], CUSTOM)
            self.assertEqual(latest(self.chat.db), old)
            self.assertEqual(current(self.chat, old)["recipe"], candidate)

    def test_saved_copy_and_pbr_validation(self):
        chat = self.chat
        change = request("Użyj koloru ostatniego materiału PBR do szkicu 3D")
        self.assertEqual(edit(chat, change)["answer"], EMPTY)
        original = parse("Wymodeluj metalowy stół")
        plan(chat, original, "Stół")
        old = latest(chat.db)
        self.assertEqual(edit(chat, change)["answer"], NO_MATERIAL)
        generate(chat, "256 #aa6134 szorstkość 45% skala 4 ziarno 512", "wood")
        source = chat.db.execute("SELECT archive FROM chat_media WHERE archive IS NOT NULL").fetchone()[0]
        with patch.object(chat.s.creative, "render") as engine, patch.object(chat, "stage") as remote:
            result = edit(chat, change)
            self.assertIn("Metal, kolor bazowy #AA6134", result["answer"])
            new = latest(chat.db)
            self.assertNotEqual(new["job"], old["job"])
            self.assertEqual(current(chat, old)["recipe"], original)
            copy = current(chat, new)["recipe"]
            self.assertEqual(copy["parts"], original["parts"])
            self.assertEqual(copy["materials"][0]["texture"], "metal")
            self.assertEqual(edit(chat, change)["answer"], SAME)
            engine.assert_not_called()
            remote.assert_not_called()
        self.assertEqual(len(list((self.root / "jobs").glob("*/recipe.json"))), 2)
        self.assertEqual(chat.db.execute("SELECT COUNT(*) FROM chat_media WHERE archive IS NULL").fetchone()[0], 1)
        self.assertEqual(chat.db.execute("SELECT archive FROM chat_media WHERE archive IS NOT NULL").fetchone()[0],
                         source)
        chat.db.execute("UPDATE chat_media SET archive=? WHERE archive IS NOT NULL", (b"damaged",))
        self.assertEqual(edit(chat, change)["answer"], NO_MATERIAL)
        (chat.s.creative._job(new["job"]) / "recipe.json").write_text("{}", encoding="utf-8")
        self.assertEqual(edit(chat, change)["answer"], INVALID)
        chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
        self.assertEqual(edit(chat, change)["answer"], EMPTY)
