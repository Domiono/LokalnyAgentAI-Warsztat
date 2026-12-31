import bpy,sys
from pathlib import Path
d=Path(sys.argv[-1])
def inspect(name):
 bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
 bpy.ops.import_scene.gltf(filepath=str(d/name/"model.glb"))
 objs=[o for o in bpy.context.scene.objects if o.type=="MESH"];assert len(objs)==5
 res={}
 for o in objs:
  points=[o.matrix_world@v.co for v in o.data.vertices]
  res[o.name.split(".")[0]]=[min(p.z for p in points),max(p.z for p in points),sum(len(f.vertices)-2 for f in o.data.polygons)]
 return res
a,b=inspect("before"),inspect("after")
for name in ("baza","boczny"):assert a[name]==b[name]
for name in ("glowica","ozdoba"):
 assert all(abs(b[name][i]-a[name][i]-.2)<1e-6 for i in (0,1))
assert abs(a["kolumna"][0]-b["kolumna"][0])<1e-6 and abs(b["kolumna"][1]-a["kolumna"][1]-.2)<1e-6
assert all(abs(b[x][1]-b[y][0])<1e-6 for x,y in (("baza","kolumna"),("kolumna","glowica"),("glowica","ozdoba")))
assert sum(v[2] for v in b.values())==60
print("STACK_IMPORT_PASS",b,"all three contacts exact")
