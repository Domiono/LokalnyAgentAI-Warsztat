import bpy,sys
from pathlib import Path
d=Path(sys.argv[-1])
def inspect(name):
 bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
 bpy.ops.import_scene.gltf(filepath=str(d/name))
 o=next(x for x in bpy.context.scene.objects if x.type=="MESH")
 p=[o.matrix_world@o.data.vertices[i.vertex_index].co for i in o.data.loops]
 world=sorted(tuple(round(float(v),6) for v in x) for x in p)
 uv=o.data.uv_layers.active
 coords=[] if uv is None else [tuple(float(v) for v in l.uv) for l in uv.data]
 return world,coords
a,old=inspect("original.glb");b,uv=inspect("model.glb");assert a==b and len(a)==6 and not old
assert len(uv)==6 and set(uv)=={(0.,0.),(1.,0.),(1.,1.),(0.,1.)}
print("UV_IMPORT_PASS 2 triangles exact geometry; UV loops",uv)
