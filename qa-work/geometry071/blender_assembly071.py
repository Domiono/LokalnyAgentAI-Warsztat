import bpy,sys,math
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
  assert abs(vol)>1e-10 and all(n==1 and edges.get((y,x))==1 for (x,y),n in edges.items())
  mat=a.data.materials[0];node=next(x for x in mat.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
  out[a.name]={'v':[tuple(float(x) for x in v) for v in verts],'pivot':tuple(a.matrix_world.translation),'mat':tuple(node.inputs['Base Color'].default_value),'triangles':len(a.data.polygons),'vol':vol}
 return out
for prefix in ("","java_"):
 for n,target,original_pivot,new_pivot,original_mat,new_mat,count,tris in [('double_holder','holder_b',(.13,0,.05),(.14,.01,.12),(.6,.66,.7),(.9,.4,.2),3,1036),('recess_disk','pocket',(0,0,.04),(.01,.01,.10),(.1,.4,.65),(.9,.4,.2),2,280)]:
  a=read(prefix+n);b=read(prefix+n+'_revision');assert len(a)==len(b)==count and set(a)==set(b);assert sum(v['triangles'] for v in a.values())==tris
  assert all(len(a[k]['v'])==len(b[k]['v']) and all(close(v,w) for v,w in zip(a[k]['v'],b[k]['v'])) for k in a)
  assert all(a[k]==b[k] for k in a if k!=target)
  assert close(a[target]['pivot'],original_pivot) and close(b[target]['pivot'],new_pivot)
  assert close(a[target]['mat'][:3],original_mat) and close(b[target]['mat'][:3],new_mat)
  assert abs(a[target]['vol']-b[target]['vol'])<1e-7
  print('BLENDER actual PASS',prefix+n,count,tris,'all corresponding world vertices within 2 µm; exact named pivot/material revision; oriented closed meshes')
