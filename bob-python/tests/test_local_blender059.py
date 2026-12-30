"""Renderer actions with isolated projects and no network or installed model."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
from creative_intent import local_only
from local_blender059 import archive, current, plan, render
from model_reopen054 import latest, local_marker, reopen
from template_preset import parse
from test_model_reopen054 import fixture
from test_photo_reopen054 import NoModel


class TestLocalBlender(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = State(Workspace(self.root), Memory(":memory:"), NoModel())
        self.addCleanup(self.state.m.db.close)
        self.state.creative.root = self.root / "jobs"
        self.chat = self.state.chat

    def test_job_validation(self):
        for suffix in (" lokalnie", " offline", " bez GitHuba", " bez chmury", " nie wysyłaj"):
            cmd = "Wymodeluj drewnianą ławkę 130x60x80 cm" + suffix
            self.assertTrue(local_only(cmd))
            result = plan(self.chat, parse(cmd), "Model")
            self.assertEqual(result["recipe"]["name"], "bench")
            anchor = self.chat.last_anchor()
            task = current(self.chat, anchor)
            self.assertEqual(task["recipe"], result["recipe"])
            file = self.state.creative._job(task["job_id"]) / "recipe.json"
            altered = dict(task["recipe"], name="changed")
            file.write_text(json.dumps(altered), encoding="utf-8")
            self.assertIsNone(current(self.chat, anchor))
        self.assertFalse(local_only("Zrób model 3D stołu"))

    def test_confirmation_and_stale_request(self):
        plan(self.chat, parse("Wymodeluj ławkę"), "Model")
        task = current(self.chat, self.chat.last_anchor())
        with patch.object(self.state.creative, "render") as renderer:
            request = {"job_id": task["job_id"], "engine": "blender"}
            for invalid in (request, dict(request, confirmation="true"),
                            dict(request, confirmation=True, job_id="bad"),
                            dict(request, confirmation=True, engine="")):
                with self.assertRaises(ValueError):
                    render(self.state, invalid)
            self.chat.add("user", "nowa wiadomość")
            with self.assertRaises(ValueError):
                render(self.state, dict(request, confirmation=True))
            renderer.assert_not_called()

    def test_reopen_integrity_after_pruning(self):
        preview, blob = fixture()
        mid = self.chat.add("assistant", "model", preview, archive=blob)
        self.assertIsNone(latest(self.chat.db))
        with self.chat.db:
            self.chat.db.execute("INSERT INTO chat_anchors VALUES(?,?)", (mid, local_marker(blob)))
        for _ in range(25):
            self.chat.add("user", "Pokaż ostatni model 3D")
            result = reopen(self.chat)
            self.assertIn("Nie zlecam ponownie", result["answer"])
        self.assertEqual(self.chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0], 1)
        self.assertEqual(latest(self.chat.db), mid)
        with self.chat.db:
            self.chat.db.execute("UPDATE chat_media SET archive=?", (blob + b"changed",))
        self.assertIsNone(latest(self.chat.db))
        self.chat.clear()
        self.assertIsNone(latest(self.chat.db))

    def test_archive_rejects_unexpected_members(self):
        for items in (["../other.png"], ["preview.png"], ["extra.txt"], ["x_orm.png"] * 2, ["x_orm.png"] * 25):
            with self.assertRaises(ValueError):
                archive(self.root, {"texture_files": items})
