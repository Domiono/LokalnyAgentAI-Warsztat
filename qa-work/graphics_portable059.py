"""Reopen both files of a freshly generated synthetic render, each in its own empty folder.

Invoked by graphics_stress059 --paired. There is deliberately no command-line option for
opening user-supplied Blender files. The child process gets only this test's copies.
"""
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile


def verify_render(engine, blob):
    from sketch_renderer059 import _PERIOD
    with tempfile.TemporaryDirectory(prefix="bob-portable-qa-") as directory:
        root = Path(directory).resolve()
        with zipfile.ZipFile(io.BytesIO(blob)) as archive:
            for ext in ("blend", "glb"):
                target = root / ext
                target.mkdir()
                name = "model." + ext
                (target / name).write_bytes(archive.read(name))
            expected = {key + "_" + suffix for key in ("primary", "secondary")
                        for suffix in ("basecolor", "normal", "orm")}
            hashes = {name: hashlib.sha256(archive.read(name + ".png")).hexdigest()
                      for name in sorted(expected)}
            report = json.loads(archive.read("report.json"))
            assert report["name"] in ("bench", "cabinet")
            checks = {"hashes": hashes, "period": _PERIOD[report["pbr"]["kind"]]}
            (root / "expected.json").write_text(json.dumps(checks), encoding="utf-8")
        env = {k: v for k, v in os.environ.items()
               if not any(t in k.upper() for t in ("TOKEN", "PASSWORD", "API_KEY", "SECRET"))}
        for key in ("HOME", "USERPROFILE", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME",
                    "BLENDER_USER_CONFIG", "BLENDER_USER_SCRIPTS", "TMP", "TEMP", "TMPDIR"):
            path = root / ("private-" + key.lower())
            path.mkdir()
            env[key] = str(path)
        env["PYTHONNOUSERSITE"] = "1"
        cmd = [str(Path(engine).expanduser().resolve(strict=True)), "--background", "--factory-startup",
               "--disable-autoexec", "--threads", "2", "--python-exit-code", "1",
               "--python", str(Path(__file__).resolve()), "--", str(root)]
        result = subprocess.run(cmd, cwd=root, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, timeout=100)
        for marker in (b"BOB_ISOLATED_BLEND_OK", b"BOB_ISOLATED_GLB_OK"):
            if marker not in result.stdout.splitlines():
                raise AssertionError("Missing portable model confirmation " + marker.decode("ascii"))
        assert result.returncode == 0
        uv, = [row for row in result.stdout.splitlines() if row.startswith(b"BOB_ISOLATED_UV ")]
        u, v = map(int, uv.split()[1:])
        print(f"PASS {report['pbr']['kind']} UV intervals U {u}, V {v}, periods {checks['period']} m, "
              "isolated .blend and .glb textures", flush=True)


def check_periods(scene, period):
    """Test actual UV intervals on the large flat faces of the two box-based fixtures."""
    counts = [0, 0]
    for obj in scene.objects:
        if obj.type != "MESH" or obj.active_material.name != "primary":
            continue
        mesh = obj.data
        layer = mesh.uv_layers.active.data
        for face in mesh.polygons:
            ids = list(face.loop_indices)
            if len(ids) != 4 or max(map(abs, face.normal)) < .99999:
                continue
            for i, j in zip(ids, ids[1:] + ids[:1]):
                a = mesh.vertices[mesh.loops[i].vertex_index].co
                b = mesh.vertices[mesh.loops[j].vertex_index].co
                length = (a-b).length
                if length < .06:
                    continue
                delta = layer[i].uv - layer[j].uv
                axis = 0 if abs(delta[0]) > abs(delta[1]) else 1
                assert abs(delta[1-axis]) < .00001
                assert abs(abs(delta[axis]) * period[axis] - length) < .00001
                counts[axis] += 1
    assert min(counts) >= 4
    print("BOB_ISOLATED_UV", *counts, flush=True)


def in_blender():
    import sys
    import bpy
    root = Path(sys.argv[-1]).resolve(strict=True)
    checks = json.loads((root / "expected.json").read_text(encoding="utf-8"))
    hashes = checks["hashes"]
    for ext in ("blend", "glb"):
        model = root / ext / ("model." + ext)
        assert list(model.parent.iterdir()) == [model]
        if ext == "blend":
            bpy.ops.wm.open_mainfile(filepath=str(model), load_ui=False, use_scripts=False)
            check_periods(bpy.context.scene, checks["period"])
        else:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.gltf(filepath=str(model))
        for key in ("primary", "secondary"):
            material = bpy.data.materials[key]
            seen = set()
            for node in material.node_tree.nodes:
                if node.type != "TEX_IMAGE":
                    continue
                image = node.image
                assert image.name.startswith(key + "_") and image.name not in seen
                seen.add(image.name)
                assert any(socket.is_linked for socket in node.outputs)
                assert image.size[0] == image.size[1] and image.size[0] in (256, 512)
                space = "sRGB" if image.name.endswith("_basecolor") else "Non-Color"
                assert image.colorspace_settings.name == space
                assert len(image.packed_files) == 1
                packed = image.packed_files[0]
                assert hashlib.sha256(packed.packed_file.data).hexdigest() == hashes[image.name]
                if ext == "blend":
                    assert packed.filepath == image.filepath_raw == "//" + image.name + ".png"
            assert seen == {name for name in hashes if name.startswith(key + "_")}
        print("BOB_ISOLATED_" + ext.upper() + "_OK", flush=True)


if __name__ == "__main__":
    in_blender()
