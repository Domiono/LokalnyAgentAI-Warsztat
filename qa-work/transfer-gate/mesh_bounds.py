"""Blender background QA: measure actual mesh vertices after importing a self-contained GLB."""
import bpy
import json
import math
import sys
from pathlib import Path

path = Path(sys.argv[sys.argv.index("--") + 1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(path))
lo = [math.inf] * 3
hi = [-math.inf] * 3
vertices = 0
meshes = 0
for obj in bpy.context.scene.objects:
    if obj.type != "MESH":
        continue
    meshes += 1
    for v in obj.data.vertices:
        p = obj.matrix_world @ v.co
        assert all(math.isfinite(x) for x in p)
        vertices += 1
        for i, x in enumerate(p):
            lo[i] = min(lo[i], x)
            hi[i] = max(hi[i], x)
assert meshes and vertices
print("QA_BOUNDS=" + json.dumps({"min":lo,"max":hi,"dimensions_m":[b-a for a,b in zip(lo,hi)],"meshes":meshes,"vertices":vertices}))
