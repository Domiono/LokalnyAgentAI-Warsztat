import bpy,json,sys
from pathlib import Path
p=Path(sys.argv[sys.argv.index("--")+1])
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p/"bound.glb"))
objs=[o for o in bpy.context.scene.objects if o.type=="MESH"]
assert len(objs)==12 and len({o.data.name for o in objs})==2
for axis in range(3):
 vals=[(o.matrix_world@v.co)[axis] for o in objs for v in o.data.vertices]
 if axis==0:assert abs(min(vals)+1.2)<1e-5 and abs(max(vals)-1.2)<1e-5
 if axis==1:assert abs(min(vals)+1.23)<1e-5 and abs(max(vals)-1.23)<1e-5
 if axis==2:assert abs(min(vals))<1e-5 and abs(max(vals)-.4)<1e-5
assert sum(len(o.data.polygons) for o in objs)==144
print("GRID_INSTANCE_IMPORT_PASS",json.dumps({"objects":len(objs),"shared_meshes":len({o.data.name for o in objs}),"triangles":sum(len(o.data.polygons) for o in objs),"grounded":True,"centered":True}))
