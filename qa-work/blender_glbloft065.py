import bpy,bmesh,sys
from pathlib import Path
d=Path(sys.argv[-1]);bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(d/'model.glb'))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
bm=bmesh.new();bm.from_mesh(mesh.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6)
assert len(bm.faces)==96 and len(bm.edges)==144 and all(e.is_manifold for e in bm.edges)
assert abs(bm.calc_volume(signed=True)-.1427043)<1e-6
vs=[mesh.matrix_world@v.co for v in bm.verts];assert abs(min(v.z for v in vs))<1e-6 and abs(max(v.z for v in vs)-1)<1e-6
print('LOFT_IMPORT_PASS',len(bm.faces),len(bm.edges),bm.calc_volume(signed=True))
