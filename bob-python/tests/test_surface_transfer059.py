"""A paired recipe and material is staged privately. Only explicit confirmation may start Blender."""
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from agent import Memory, Workspace
from gui import State
from local_blender059 import current, plan as sketch, render
from material_chat059 import generate
from png_alpha056 import decode
from sketch_preview059 import latest
from surface_transfer059 import (request, decode as read_package, inputs, plan, HELP, NO_MAPS, BAD_MAPS,
                                  EMPTY, SOLID, FILENAME)
from template_preset import parse
from test_photo_reopen054 import NoModel, png_fixture


class TestSurfaceTransfer(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.state = State(Workspace(self.root), Memory(":memory:"), NoModel())
        self.addCleanup(self.state.m.db.close)
        self.state.creative.root = self.root / "jobs"
        self.state.materials.root = self.root / "materials"
        self.chat = self.state.chat
        self.model = parse("Wymodeluj drewnianą ławkę 130x55x83 cm")
        self.engine = self.root / "blender"
        self.engine.write_bytes(b"fixture")

    def start(self):
        sketch(self.chat, self.model, "Ławka")
        generate(self.chat, "256 #aa6134 szorstkość 45% skala 4 ziarno 17", "metal")
        return self.chat.db.execute("SELECT archive FROM chat_media WHERE archive IS NOT NULL").fetchone()[0]

    def test_commands_refusals_and_context(self):
        self.assertEqual(request("Przygotuj render szkicu 3D z PBR"), "")
        self.assertEqual(request("Przygotuj lokalny render ostatniego szkicu 3D z ostatnim materiałem PBR."), "")
        self.assertEqual(request('Przygotuj render szkicu 3D z PBR z pliku "Mapy/Tło A.zip".'), "Mapy/Tło A.zip")
        self.assertIsNone(request("Pokaż szkic 3D z materiałem PBR"))
        self.assertIsNone(request("Zrób zdjęcie szkicu 3D"))
        self.assertEqual(plan(self.chat, "")["answer"], EMPTY)
        sketch(self.chat, self.model, "Ławka")
        self.assertEqual(plan(self.chat, "")["answer"], NO_MAPS)
        for path in ("../maps.zip", "C:/user/maps.zip", "maps.txt", ".git/maps.zip", "https://example.test/x.zip"):
            self.assertEqual(plan(self.chat, path)["answer"], HELP)
        self.assertEqual(plan(self.chat, "brak.zip")["answer"], BAD_MAPS)
        self.model["materials"][0]["texture"] = "solid"
        sketch(self.chat, self.model, "Jednolity")
        self.assertEqual(plan(self.chat, "")["answer"], SOLID)
        self.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
        self.assertEqual(plan(self.chat, "")["answer"], EMPTY)

    def test_saved_maps_are_staged_and_rechecked(self):
        original = self.start()
        source = latest(self.chat.db)
        with patch.object(self.chat, "stage") as remote, patch("creative_recipe.subprocess.run") as runner:
            response = plan(self.chat, "")
            self.assertIn("wariant 3D z materiałem PBR „metal”", response["answer"])
            anchor = self.chat.last_anchor()
            self.assertEqual(latest(self.chat.db), source)
            job = self.state.creative._job(anchor["job"])
            self.assertEqual(current(self.chat, anchor)["recipe"], self.model)
            self.assertEqual((job / FILENAME).read_bytes(), original)
            recipe, scans = read_package(original)
            maps = inputs(job, anchor["pbr"])
            self.assertEqual((maps["kind"], maps["resolution"]), ("metal", 256))
            for i, key in enumerate(("basecolor", "normal", "orm")):
                w, h, count, pixels, _, _ = decode(maps[key])
                self.assertEqual((w, h, count), (256, 256, 3))
                stride = 256*(1 if i == 2 else 3)+1
                expected = b"".join(scans[i][j+1:j+stride] for j in range(0, len(scans[i]), stride))
                if key == "orm":
                    self.assertEqual(set(pixels[::3]), {255})
                    self.assertEqual(set(pixels[2::3]), {224})
                    self.assertEqual(pixels[1::3], expected)
                else:
                    self.assertEqual(pixels, expected)
            self.assertEqual(recipe["seed"], 17)
            with self.assertRaises(ValueError):
                render(self.state, {"job_id": anchor["job"], "engine": str(self.engine)})
            (job / FILENAME).write_bytes(b"changed")
            self.assertIsNone(current(self.chat, anchor))
            with self.assertRaises(ValueError):
                render(self.state, {"job_id": anchor["job"], "engine": str(self.engine), "confirmation": True})
            self.assertFalse((job / "output").exists())
            runner.assert_not_called()
            remote.assert_not_called()

    def test_archive_shape_integrity_and_file_snapshot(self):
        original = self.start()
        path = self.root / FILENAME
        with zipfile.ZipFile(io.BytesIO(original)) as archive:
            items = {name: archive.read(name) for name in archive.namelist()}
        duplicate = b'{"maps":[],'+items["report.json"][1:]
        for name, value in (("normal.png", b"incomplete"), ("height.png", None),
                            ("report.json", b"[]"), ("report.json", duplicate), ("../other", b"x")):
            altered = dict(items)
            if value is None:
                del altered[name]
            else:
                altered[name] = value
            with zipfile.ZipFile(path, "w") as archive:
                for key, raw in altered.items():
                    archive.writestr(key, raw)
            self.assertEqual(plan(self.chat, FILENAME)["answer"], BAD_MAPS)
        path.write_bytes(original+b"trailing")
        self.assertEqual(plan(self.chat, FILENAME)["answer"], BAD_MAPS)
        self.assertEqual(len(list((self.root / "jobs").glob("*/recipe.json"))), 1)
        path.write_bytes(original)
        self.assertIn("Przygotowałem lokalny wariant", plan(self.chat, FILENAME)["answer"])
        anchor = self.chat.last_anchor()
        self.assertEqual(path.read_bytes(), original)
        path.unlink()
        self.assertEqual(current(self.chat, anchor)["recipe"], self.model)
        self.assertEqual(self.state.creative._job(anchor["job"]).joinpath(FILENAME).read_bytes(), original)

    def test_interrupted_write_and_strict_recovery(self):
        self.start()
        plan(self.chat, "")
        anchor = self.chat.last_anchor()
        job = self.state.creative._job(anchor["job"])
        command = {"job_id": anchor["job"], "confirmation": True, "engine": str(self.engine)}

        def fake_files(cmd, **kwargs):
            self.assertEqual(cmd[-2:], ["metal", "256"])
            output = Path(cmd[-3])
            names = sorted(m["id"]+"_"+suffix+".png" for m in self.model["materials"]
                           for suffix in ("normal", "basecolor", "orm"))
            report = {"name": self.model["name"], "objects": len(self.model["parts"]),
                      "materials": len(self.model["materials"]), "texture_files": names,
                      "pbr": {"kind": "metal", "resolution": 256}}
            (output / "report.json").write_text(json.dumps(report), encoding="utf-8")
            (output / "model.glb").write_bytes(b"glTF"+b"0"*20)
            (output / "model.blend").write_bytes(b"BLENDER"+b"0"*20)
            for name in names+["preview.png"]:
                image = (output.parent / name.replace("primary_", "pbr_"))
                data = image.read_bytes() if name.startswith("primary_") else png_fixture()
                (output / name).write_bytes(data)
            return subprocess.CompletedProcess(cmd, 0)

        def changed_pixel(cmd, **kwargs):
            result = fake_files(cmd, **kwargs)
            (Path(cmd[-3]) / "primary_normal.png").write_bytes(png_fixture())
            return result

        with patch("creative_recipe.inspect_glb", return_value=True):
            with patch("creative_recipe.subprocess.run", side_effect=changed_pixel):
                with self.assertRaisesRegex(ValueError, "zgodności mapy"):
                    render(self.state, command)
            self.assertFalse((job / "output").exists())
            self.assertFalse(list(job.glob("render-*")))
            with patch("creative_recipe.subprocess.run", side_effect=fake_files) as runner:
                with patch.object(self.chat, "add", side_effect=OSError("interrupted DB write")):
                    with self.assertRaisesRegex(OSError, "interrupted"):
                        render(self.state, command)
                self.assertTrue(current(self.chat, anchor)["recover"])
                self.assertIsNone(current(self.chat, dict(anchor, kind="local_blender")))
                with self.assertRaises(ValueError):
                    render(self.state, command)
                restored = render(self.state, dict(command, recover=True))
                self.assertIn("Odzyskałem sprawdzony model", restored["answer"])
                self.assertEqual(runner.call_count, 1)
