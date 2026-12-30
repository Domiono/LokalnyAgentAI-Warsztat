"""Renderer packaging plus opt-in end-to-end rendering with an installed Blender."""
import ast
import json
import os
from pathlib import Path
import struct
import tempfile
import unittest

from creative_recipe import CreativeJobs
from template_preset import parse


class TestBlenderLocal(unittest.TestCase):
    def test_map_periods_match_sketch(self):
        """Check all tile sizes without importing bpy or executing the renderer."""
        from sketch_renderer059 import _PERIOD
        from surface_detail059 import KINDS
        script = Path(__file__).resolve().parents[1] / "creative_blender.py"
        tree = ast.parse(script.read_text(encoding="utf-8"))
        period, = [ast.literal_eval(node.value) for node in tree.body
                   if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
                   and node.targets[0].id == "PERIOD_METRES"]
        self.assertEqual(set(period), set(KINDS) | {"solid"})
        for kind in sorted(KINDS):
            with self.subTest(kind=kind):
                self.assertEqual(period[kind], _PERIOD[kind])

    def test_bundled_renderer(self):
        package = Path(__file__).resolve().parents[1]
        script = package / "creative_blender.py"
        self.assertTrue(script.is_file() and not script.is_symlink())
        compile(script.read_text(encoding="utf-8"), str(script), "exec")
        remote = package.parent / "creative" / script.name
        if remote.is_file():
            self.assertEqual(script.read_bytes(), remote.read_bytes())

    @unittest.skipUnless(os.environ.get("BOB_QA_BLENDER"), "Set BOB_QA_BLENDER to a trusted Blender executable")
    def test_local_render_and_portability(self):
        from png_alpha056 import decode
        with tempfile.TemporaryDirectory(prefix="bob-local-qa-") as directory:
            workshop = CreativeJobs(Path(directory) / "jobs")
            recipe = parse("Zrób model 3D drewnianej ławki 180x55x83 cm")
            task = workshop.prepare(recipe)
            report = workshop.render(task["job_id"], os.environ["BOB_QA_BLENDER"])
            output = Path(task["directory"]) / "output"
            self.assertEqual(report["dimensions_m"], [1.8, .55, .83])
            self.assertEqual(report["objects"], len(recipe["parts"]))
            self.assertEqual(report["glb_verified"]["external_references"], [])
            self.assertEqual(len(report["texture_files"]), 6)
            self.assertEqual(decode((output / "preview.png").read_bytes())[:2], (720, 540))
            for file in output.iterdir():
                self.assertFalse(Path(directory).name.encode() in file.read_bytes(), file.name)
            data = (output / "model.glb").read_bytes()
            n, = struct.unpack_from("<I", data, 12)
            document = json.loads(data[20:20+n])
            for material in document["materials"]:
                self.assertIn("normalTexture", material)
                pbr = material["pbrMetallicRoughness"]
                self.assertIn("baseColorTexture", pbr)
                map_index = pbr["metallicRoughnessTexture"]["index"]
                index = document["textures"][map_index]["source"]
                entry = document["images"][index]
                self.assertEqual(entry["mimeType"], "image/png")
                view = document["bufferViews"][entry["bufferView"]]
                start = n + 28 + view.get("byteOffset", 0)
                w, h, channels, pixels, _, _ = decode(data[start:start+view["byteLength"]])
                self.assertEqual((w, h), (256, 256))
                self.assertIn(channels, (3, 4))
                self.assertEqual(set(pixels[::channels]), {255})
                self.assertGreater(len(set(pixels[1::channels])), 3)
                expected_metal = 0 if material["name"] == "primary" else 166
                self.assertEqual(set(pixels[2::channels]), {expected_metal})
            with self.assertRaises(ValueError):
                workshop.render(task["job_id"], os.environ["BOB_QA_BLENDER"])
