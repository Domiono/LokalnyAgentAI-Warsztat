import bpy,sys
from pathlib import Path
D=Path(sys.argv[-1])
def close(x,y):return all(abs(a-b)<2e-6 for a,b in zip(x,y))
def read(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(D/(n+'.glb')))
 out={}
 for a in bpy.context.scene.objects:
  assert a.type=='MESH'
  verts=[a.matrix_world@v.co for v in a.data.vertices];edges={};vol=0
  for f in a.data.polygons:
   i,j,k=f.vertices;vol+=verts[i].dot(verts[j].cross(verts[k]))/6
   for x,y in ((i,j),(j,k),(k,i)):edges[x,y]=edges.get((x,y),0)+1
  assert vol>1e-10 and all(n==1 and edges.get((y,x))==1 for (x,y),n in edges.items())
  mat=a.data.materials[0];node=next(x for x in mat.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
  out[a.name]={'v':[tuple(float(x) for x in v) for v in verts],'pivot':tuple(a.matrix_world.translation),'mat':tuple(node.inputs['Base Color'].default_value),'triangles':len(a.data.polygons),'vol':vol}
 assert set(out)=={'pedestal','bored_cap'}
 return out
a=read('bored_pedestal');b=read('bored_pedestal_revision');c=read('bored_pedestal_pivot')
for x in (b,c):
 assert a['pedestal']==x['pedestal']
 assert all(len(a[k]['v'])==len(x[k]['v']) and all(close(v,w) for v,w in zip(a[k]['v'],x[k]['v'])) for k in a)
 assert abs(a['bored_cap']['vol']-x['bored_cap']['vol'])<2e-7
assert close(a['bored_cap']['pivot'],(0,0,.04)) and close(b['bored_cap']['pivot'],(.01,.01,.10)) and close(c['bored_cap']['pivot'],(.02,.01,.09))
assert close(a['bored_cap']['mat'][:3],(.6,.65,.7)) and close(b['bored_cap']['mat'][:3],(.9,.4,.2)) and b['bored_cap']['mat']==c['bored_cap']['mat']
print('BLENDER actual PASS unseen bored pedestal originals+two revisions, exact named material/pivot, every corresponding world vertex within 2µm, base unchanged, closed and oriented; triangles',sum(x['triangles'] for x in a.values()),'positive volumes',[x['vol'] for x in a.values()])
