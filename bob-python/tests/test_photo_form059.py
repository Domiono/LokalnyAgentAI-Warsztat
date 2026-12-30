"""Verify form integrity without running the image engine or installing a model."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from photo_jobs import PhotoJobs


class TestPhotoForm(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.jobs = PhotoJobs(work.name)
        job = self.jobs.prepare("Latarnia o zmierzchu, północne wybrzeże", 4, 17)
        self.job = job["job_id"]
        self.recipe = job["request"]
        self.path = Path(job["directory"]) / "photo.json"

    def test_exact_snapshot_windows_and_posix_newlines(self):
        before = self.recipe.copy()
        for newline in ("\r\n", "\n"):
            self.path.write_bytes(json.dumps(before, ensure_ascii=False, indent=2)
                                  .replace("\n", newline).encode())
            self.assertEqual(self.jobs.request(self.job), before)
            self.assertEqual(self.jobs.request(self.job, expected_request=before), before)
        self.assertEqual(self.recipe, before)

    def test_refusal_precedes_engine_and_model(self):
        original = self.path.read_bytes()
        malformed = (original.replace(b'"seed": 17', b'"seed": 18'),
                     original.replace(b'"seed": 17', b'"seed": 18, "seed": 17'),
                     original.replace(b'"width": 512', b'"width": 513'),
                     original.replace(b"Latarnia", b"Rynek"), original+b"true", b"\xff",
                     b"", b" "*8193)
        with patch("photo_jobs.verify_model") as model, patch("photo_jobs.subprocess.run") as engine:
            for bad in malformed:
                self.path.write_bytes(bad)
                with self.assertRaisesRegex(ValueError, "zmienił się|rozmiar zadania"):
                    self.jobs.render(self.job, "", "", expected_request=self.recipe)
            self.path.write_bytes(original)
            for stale in (dict(self.recipe, seed=18), dict(self.recipe, prompt="Inny opis"), {}):
                with self.assertRaisesRegex(ValueError, "zmienił się"):
                    self.jobs.render(self.job, "", "", expected_request=stale)
            model.assert_not_called()
            engine.assert_not_called()
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_packaged_profiles_match(self):
        package = Path(__file__).resolve().parents[1]
        other = package.parent / "creative" / "photo_jobs.py"
        if other.is_file():
            self.assertEqual(other.read_bytes(), (package / other.name).read_bytes())
