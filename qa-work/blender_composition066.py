import bpy,sys,json,collections
from pathlib import Path
root=Path(sys.argv[-1])
def clear():
 bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
def metrics():
 objs=[o for o in bpy.context.scene.objects if o.type=="MESH"]
 triangles=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in objs)
 ps=[o.matrix_world@v.co for o in objs for v in o.data.vertices]
 dims=[max(p[k] for p in ps)-min(p[k] for p in ps) for k in range(3)]
 return len(objs),triangles,dims,sorted(tuple(round(float(a),6) for a in v) for v in ps)
for name in ("table","rack","radial"):
 d=root/name;report=json.loads((d/"report.json").read_text())
 clear();bpy.ops.import_scene.gltf(filepath=str(d/"model.glb"))
 first=metrics();assert first[0]==report["parts"] and first[1]==report["triangles"]
 assert all(abs(a-b)<2e-6 for a,b in zip(first[2],[report["dimensions_m"][0],report["dimensions_m"][2],report["dimensions_m"][1]]))
 bpy.ops.export_scene.gltf(filepath=str(d/"roundtrip.glb"),export_format="GLB")
 clear();bpy.ops.import_scene.gltf(filepath=str(d/"roundtrip.glb"))
 second=metrics();assert first[:2]==second[:2] and all(abs(a-b)<2e-6 for a,b in zip(first[2],second[2]))
 assert set(first[3])==set(second[3]),(name,len(first[3]),len(second[3]))
 print("COMPOSITION_ROUNDTRIP_PASS",name,first[:3])
