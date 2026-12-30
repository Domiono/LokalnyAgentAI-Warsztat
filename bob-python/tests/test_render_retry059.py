"""Fault injection for file publication and the adjacent chat DB commit."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
from local_blender059 import current, plan, render
from template_preset import parse
from test_photo_reopen054 import NoModel, png_fixture


class TestRenderRetry(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = State(Workspace(self.root), Memory(":memory:"), NoModel())
        self.addCleanup(self.state.m.db.close)
        self.state.creative.root = self.root / "jobs"
        self.chat = self.state.chat
        self.recipe = parse("Wymodeluj ławkę")
        plan(self.chat, self.recipe, "test")
        self.anchor = self.chat.last_anchor()
        self.job = self.state.creative._job(self.anchor["job"])
        # This is data for the mocked process call. No executable is installed.
        self.engine = self.root / "blender"
        self.engine.write_bytes(b"fixture")
        self.request = {"job_id": self.anchor["job"], "engine": str(self.engine), "confirmation": True}

    def assert_retryable(self):
        self.assertFalse((self.job / "output").exists())
        self.assertEqual(list(self.job.glob("render-*")), [])
        self.assertEqual(current(self.chat, self.anchor)["recipe"], self.recipe)
        self.assertEqual(self.chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0], 0)

    def test_interruption_and_partial_files(self):
        def partial(cmd, **kwargs):
            self.assertNotEqual(Path(cmd[-2]), self.job / "recipe.json")
            self.assertEqual(json.loads(Path(cmd[-2]).read_bytes()), self.recipe)
            (Path(cmd[-1]) / "model.glb").write_bytes(b"partial")
            return subprocess.CompletedProcess(cmd, 0)
        for failure, error in ((partial, (OSError, ValueError)),
                               (subprocess.TimeoutExpired("blender", 1), ValueError),
                               (KeyboardInterrupt(), KeyboardInterrupt)):
            with self.subTest(error=error), patch("creative_recipe.subprocess.run", side_effect=failure):
                with self.assertRaises(error):
                    render(self.state, self.request)
                self.assert_retryable()

    def test_approval_is_pinned_before_start(self):
        with patch("creative_recipe.subprocess.run") as runner:
            with self.assertRaises(ValueError):
                self.state.creative.render(self.anchor["job"], self.engine, expected_recipe=parse("Wymodeluj stół"))
            runner.assert_not_called()
        self.assert_retryable()

    def fake_files(self, cmd, **kwargs):
        out = Path(cmd[-1])
        maps = sorted(m["id"]+"_"+suffix+".png" for m in self.recipe["materials"]
                      for suffix in ("normal", "basecolor", "orm"))
        report = {"name": self.recipe["name"], "objects": len(self.recipe["parts"]),
                  "materials": len(self.recipe["materials"]), "texture_files": maps}
        (out / "report.json").write_text(json.dumps(report), encoding="utf-8")
        (out / "model.glb").write_bytes(b"glTF"+b"0"*20)
        (out / "model.blend").write_bytes(b"BLENDER"+b"0"*20)
        for name in maps + ["preview.png"]:
            (out / name).write_bytes(png_fixture())
        return subprocess.CompletedProcess(cmd, 0)

    def test_failed_packaging_does_not_publish(self):
        with patch("creative_recipe.subprocess.run", side_effect=self.fake_files), \
                patch("creative_recipe.inspect_glb", return_value=True), \
                patch("local_blender059.archive", side_effect=ValueError("size limit")):
            with self.assertRaisesRegex(ValueError, "size limit"):
                render(self.state, self.request)
        self.assert_retryable()

    def test_interrupted_chat_write_and_receipt(self):
        with patch("creative_recipe.subprocess.run", side_effect=self.fake_files) as runner, \
                patch("creative_recipe.inspect_glb", return_value=True):
            with patch.object(self.chat, "add", side_effect=OSError("interrupted DB write")):
                with self.assertRaisesRegex(OSError, "interrupted"):
                    render(self.state, self.request)
            self.assertTrue(current(self.chat, self.anchor)["recover"])
            req = {"job_id": self.anchor["job"], "confirmation": True, "recover": True}
            file = self.job / "output" / "primary_normal.png"
            original = file.read_bytes()
            file.write_bytes(original + b"changed")
            with self.assertRaisesRegex(ValueError, "zmieniły"):
                render(self.state, req)
            file.write_bytes(original)
            with self.assertRaises(ValueError):
                render(self.state, self.request)
            self.assertIn("Odzyskałem", render(self.state, req)["answer"])
            self.assertEqual(runner.call_count, 1)
        self.assertEqual(self.chat.db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0], 1)
