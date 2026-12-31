import bpy,bmesh,json,sys,pathlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=pathlib.Path(sys.argv[sys.argv.index('--')+1]);proof=json.loads((p/'new-shape.report.json').read_text())
for f in ['new-shape.glb','new-shape-jvm.glb']:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p/f))
 objects=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(objects)==1
 o=objects[0];b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world)
 assert all(e.is_manifold and e.is_contiguous for e in b.edges) and len(b.faces)==proof['triangles']
 assert all(abs(a-z)<1e-5 for a,z in zip(o.dimensions,[.4,.4,.24]))
 assert abs(b.calc_volume(signed=True)-proof['volume'])<1e-8
 assert len(b.verts)-len(b.edges)+len(b.faces)==0
 shader=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 assert all(abs(shader.inputs['Base Color'].default_value[i]-v)<1e-6 for i,v in enumerate([.24,.57,.31]))
 assert abs(shader.inputs['Metallic'].default_value-.15)<1e-6 and abs(shader.inputs['Roughness'].default_value-.7)<1e-6
 tree=BVHTree.FromBMesh(b);assert tree.ray_cast(Vector((0,0,.4)),Vector((0,0,-1)))[0] is None
 assert tree.ray_cast(Vector((.15,0,.4)),Vector((0,0,-1)))[0] is not None
 print('ACTUAL_BLENDER_PASS',f,'faces',len(b.faces),'volume',b.calc_volume(signed=True),'dims',tuple(o.dimensions),'genus1 ray clearance material',flush=True)
 b.free()
