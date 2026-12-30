"""One map must never appear in chat as a finished four-map job."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import material_jobs as jobs
from pbr_verify054 import map_check, NAMES


class TestMaterialRetry(unittest.TestCase):
    def test_interrupted_write_can_retry_without_overwriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "complete"
            recipe = jobs.preset("wood", 256, 21)
            maps = jobs.generate_maps(recipe)
            save = jobs._write_checked

            def stop(path, data):
                if path.name == "roughness.png":
                    raise InterruptedError("simulated stop")
                save(path, data)

            with patch.object(jobs, "generate_maps", return_value=maps):
                with patch.object(jobs, "_write_checked", side_effect=stop):
                    with self.assertRaises(InterruptedError):
                        jobs.generate(recipe, out)
                self.assertEqual(list(root.iterdir()), [])
                report = jobs.generate(recipe, out)
            self.assertEqual(report["maps"], list(NAMES))
            self.assertEqual(len(list(out.iterdir())), 5)
            for i, name in enumerate(NAMES):
                self.assertTrue(map_check((out / name).read_bytes(), 256, 3 if i < 2 else 1))
            backup = (out / NAMES[0]).read_bytes()
            with self.assertRaises(ValueError):
                jobs.generate(jobs.preset("metal", 256), out)
            self.assertEqual(backup, (out / NAMES[0]).read_bytes())

    def test_bad_seam_does_not_leave_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            maps = {name: (bytearray(256*256*c), c) for name, c in zip(NAMES, (3, 3, 1, 1))}
            maps["height.png"][0][0] = 100
            with patch.object(jobs, "generate_maps", return_value=maps):
                with self.assertRaises(ValueError):
                    jobs.generate(jobs.preset("metal", 256), root / "bad")
            self.assertEqual(list(root.iterdir()), [])
