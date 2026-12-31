import bpy,bmesh,sys
from pathlib import Path
d=Path(sys.argv[-1]);bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(d/'model.glb'))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
bm=bmesh.new();bm.from_mesh(mesh.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6)
assert len(bm.faces)==1056 and len(bm.edges)==1584 and all(e.is_manifold for e in bm.edges)
assert abs(bm.calc_volume(signed=True)-.0123470269)<1e-6
print('BEZIER_IMPORT_PASS',len(bm.faces),len(bm.edges),bm.calc_volume(signed=True))
