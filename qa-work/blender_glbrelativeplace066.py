import bpy,json,sys
from pathlib import Path
p=Path(sys.argv[-1]);out={}
for name in ("before","after"):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p/(name+".glb")))
 meshes={o.name:o for o in bpy.context.scene.objects if o.type=="MESH"}
 assert len(meshes)==4
 out[name]={}
 for n,o in meshes.items():
  pts=[list(o.matrix_world@v.co) for v in o.data.vertices]
  out[name][n]={"pts":pts,"uv":[list(u.uv) for u in o.data.uv_layers.active.data],"faces":len(o.data.polygons),"bounds":[[min(x[k] for x in pts) for k in range(3)],[max(x[k] for x in pts) for k in range(3)]]}
for n,old in out["before"].items():
 new=out["after"][n];delta=(-2,0,.25) if n in ("cargo","lid") else (0,0,0)
 assert old["uv"]==new["uv"] and old["faces"]==new["faces"]==12
 assert all(abs(a[k]+delta[k]-b[k])<1e-6 for a,b in zip(old["pts"],new["pts"]) for k in range(3))
after=out["after"];gap=after["cargo"]["bounds"][0][2]-after["base"]["bounds"][1][2]
assert abs(gap-.05)<1e-6
print("PROOF",json.dumps({"faces":sum(x["faces"] for x in after.values()),"moved_faces":24,"gap_m":gap,"world_bounds":{k:{n:v["bounds"] for n,v in s.items()} for k,s in out.items()},"UV_preserved":True}))
