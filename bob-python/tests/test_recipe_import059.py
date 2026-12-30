"""Cross-device recipe data is explicitly requested, validated and pinned as a local draft."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
from local_blender059 import current
from recipe_import059 import CAP, HELP, INVALID, decode, load, request, valid_path
from template_preset import parse
from test_photo_reopen054 import NoModel


class TestRecipeImport(unittest.TestCase):
    def test_commands_and_paths(self):
        self.assertEqual(request("Wczytaj receptę 3D z pliku modele/Ławka 2.json"), "modele/Ławka 2.json")
        self.assertEqual(request('Otworz szkic 3D "Model.JSON".'), "Model.JSON")
        self.assertEqual(request("Zaimportuj receptę Blendera z projektu „Mój szkic.json”"), "Mój szkic.json")
        self.assertTrue(valid_path("modele/Ławka 2.json"))
        for path in ("../out.json", "hidden/.foo.json", "a//b.json", "a/b/c/d/e/f/g/h/i.json",
                     "C:/file.json", "https://example.net/x.json", "x.py", "/root.json", ""):
            self.assertFalse(valid_path(path), path)
        for text in ("Jak wczytać receptę 3D?", "Pokaż ostatni model 3D", "Otwórz plik model.json"):
            self.assertIsNone(request(text))

    def test_strict_data_only(self):
        recipe = parse("Wymodeluj drewnianą ławkę")
        raw = json.dumps(recipe).encode()
        self.assertEqual(decode(b"\xef\xbb\xbf"+raw), recipe)
        for bad in (b"", b" "*CAP + raw, raw+b"true", b"//test\n"+raw,
                    b'{"name":"duplicate",'+raw[1:], b'{"name":"bad\xff"}',
                    json.dumps({**recipe, "script": "unused"}).encode(),
                    raw.replace(b'"secondary"', b'"PRIMARY"'),
                    raw.replace(b'"secondary"', b'1')):
            with self.assertRaises((ValueError, TypeError)):
                decode(bad)

    def test_snapshot_is_local_even_with_a_connected_repo(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            project = root / "project"
            project.mkdir()
            state = State(Workspace(project), Memory(":memory:"), NoModel())
            self.addCleanup(state.m.db.close)
            state.creative.root = root / "jobs"
            state.repo = object()
            file = project / "Stół.json"
            recipe = parse("Wymodeluj stół 130x65x72 cm")
            file.write_text(json.dumps(recipe), encoding="utf-8")
            self.assertEqual(load(state.chat, "../Stół.json")["answer"], HELP)
            self.assertEqual(load(state.chat, "absent.json")["answer"], INVALID)
            with patch.object(state.creative, "render") as engine, patch.object(state.chat, "stage") as remote:
                response = load(state.chat, file.name)
                self.assertIn("Wczytałem lokalną receptę 3D", response["answer"])
                self.assertEqual(json.loads(file.read_bytes()), recipe)
                file.write_bytes(b"{}")
                self.assertEqual(current(state.chat, state.chat.last_anchor())["recipe"], recipe)
                self.assertEqual(load(state.chat, file.name)["answer"], INVALID)
                self.assertEqual(len(list(state.creative.root.iterdir())), 1)
                engine.assert_not_called()
                remote.assert_not_called()
