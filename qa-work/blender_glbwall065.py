import bpy,bmesh,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path(sys.argv[-1]);bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(d/'model.glb'))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
bm=bmesh.new();bm.from_mesh(mesh.data);bmesh.ops.transform(bm,verts=bm.verts,matrix=mesh.matrix_world);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6)
assert len(bm.faces)==120 and len(bm.edges)==180 and all(e.is_manifold for e in bm.edges)
assert abs(bm.calc_volume(signed=True)-1.734)<1e-6
tree=BVHTree.FromBMesh(bm)
for x,z,hit in ((-.0+(.4+.9/2)-2.1,1.05,False),(.5,1.5,False),(-1.9,1,True),(1.8,1,True)):
 result=tree.ray_cast(Vector((x,-1,z)),Vector((0,1,0)),2)
 assert (result[0] is not None)==hit,(x,z,result)
print('WALL_IMPORT_PASS',len(bm.faces),len(bm.edges),bm.calc_volume(signed=True),'through_holes_ray_cast_pass')
