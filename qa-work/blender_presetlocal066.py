import bpy,sys,json
from pathlib import Path
p=Path(sys.argv[-1]);bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(p/"chair.glb"))
meshes={o.name:o for o in bpy.context.scene.objects if o.type=="MESH"}
assert len(meshes)==8
boxes={}
faces=0
for name,o in meshes.items():
 pts=[o.matrix_world@v.co for v in o.data.vertices];boxes[name]=[[min(x[k] for x in pts) for k in range(3)],[max(x[k] for x in pts) for k in range(3)]]
 assert o.data.uv_layers.active is not None
 faces+=len(o.data.polygons)
lo=[min(b[0][k] for b in boxes.values()) for k in range(3)];hi=[max(b[1][k] for b in boxes.values()) for k in range(3)]
assert all(abs((hi[k]-lo[k])-d)<1e-6 for k,d in enumerate((.46,.52,.85)))
assert abs(lo[2])<1e-6
for i in range(2):
 assert abs(boxes[f"front_leg_{i}"][1][2]-boxes["seat"][0][2])<1e-6
 assert abs(boxes[f"rear_upright_{i}"][1][2]-boxes["backrest"][1][2])<1e-6
print("PROOF",json.dumps({"parts":len(meshes),"faces":faces,"dimensions_m":[hi[k]-lo[k] for k in range(3)],"ground":lo[2],"embedded_images":[list(i.size) for i in bpy.data.images],"seat_bottom":boxes["seat"][0][2],"parts_world_bounds":boxes}))
