import bpy,bmesh,json,sys,pathlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=pathlib.Path(sys.argv[sys.argv.index('--')+1])
for n in ['ring-before','ring-after','cup-before','cup-after','joined-before','joined-after']:
 report=json.loads((p/(n+'.report.json')).read_text());spec=json.loads((p/(n+'.json')).read_text())
 for suffix in ('.model.glb','.jvm.glb'):
  bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p/(n+suffix)))
  o=next(o for o in bpy.context.scene.objects if o.type=='MESH');b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world)
  assert all(e.is_manifold and e.is_contiguous for e in b.edges);assert len(b.faces)==report['triangles']
  volume=b.calc_volume(signed=True);assert abs(volume-report['volume'])<=1e-8
  assert 1-(len(b.verts)-len(b.edges)+len(b.faces))//2==report['genus']
  dims=[q-p for p,q in zip(*report['bounds'])];assert all(abs(a-z)<1e-5 for a,z in zip(o.dimensions,dims))
  m=spec['material'];shader=next(q for q in o.data.materials[0].node_tree.nodes if q.type=='BSDF_PRINCIPLED')
  assert all(abs(shader.inputs['Base Color'].default_value[i]-v)<1e-6 for i,v in enumerate(m['baseColor']))
  assert abs(shader.inputs['Metallic'].default_value-m['metallic'])<1e-6 and abs(shader.inputs['Roughness'].default_value-m['roughness'])<1e-6
  tree=BVHTree.FromBMesh(b)
  def ray(x):return tree.ray_cast(Vector((x,0,.4)),Vector((0,0,-1)))[0]
  if n.startswith('ring'):
   assert ray(-.08) is None and ray(.08) is None
   assert (ray(.12) is None)==n.endswith('after')
  elif n.startswith('cup'):
   assert abs(ray(0).z-(-.1 if n.endswith('after') else -.115))<1e-5
  else:
   assert (ray(.28) is None)==n.endswith('after')
  print('ACTUAL_BLENDER_PASS',n,suffix,'triangles',len(b.faces),'genus',report['genus'],'volume',volume,'dims',tuple(o.dimensions),flush=True);b.free()
