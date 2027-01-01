"""Actual Blender reimport old source, Java and desktop replacement output; no image synthesis."""
import bpy,sys,json,collections
from pathlib import Path
from mathutils import Vector
D=Path(sys.argv[-1])
def tri_key(a):
 q=tuple(tuple(round(v,6) for v in x) for x in a);return min(q,q[1:]+q[:1],q[2:]+q[:2])
def near(a,b,t=2e-6):return all(abs(x-y)<=t for x,y in zip(a,b))
def load(file,edited):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(D/file));rows={}
 expected=['deck','central','left']+(['right'] if edited else [])
 for o in bpy.context.scene.objects:
  assert o.type=='MESH' and o.name in expected
  w=[o.matrix_world@v.co for v in o.data.vertices];tri=collections.Counter();edges=collections.Counter();verts=set();vol=0
  for p in o.data.polygons:
   assert len(p.vertices)==3 and p.area>1e-12
   a,b,c=[w[i] for i in p.vertices];k=tri_key((a,b,c));tri[k]+=1;verts.update(k);vol+=a.dot(b.cross(c))/6
   for x,y in ((k[0],k[1]),(k[1],k[2]),(k[2],k[0])):edges[x,y]+=1
  assert all(n==1 and edges.get((y,x))==1 for (x,y),n in edges.items()) and len(verts)-len(edges)/2+len(o.data.polygons)==2 and vol>0
  bs=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED');mat=list(bs.inputs['Base Color'].default_value[:3])+[bs.inputs['Metallic'].default_value,bs.inputs['Roughness'].default_value]
  rows[o.name]={'tri':tri,'triangles':len(o.data.polygons),'vol':vol,'pivot':list(o.matrix_world.translation),'material':mat}
  if o.name=='central':assert len(tri)==(12 if edited else 252)
  else:assert len(tri)==12
 assert set(rows)==set(expected)
 contacts=[('central',[[-.05,-.04,.04],[.05,-.04,.04],[0,.05,.04]]),('left',[[-.22,-.03,.04],[-.18,-.03,.04],[-.2,.03,.04]])]
 if edited:contacts.append(('right',[[.18,-.03,.04],[.22,-.03,.04],[.2,.03,.04]]))
 for u,samples in contacts:
  for x,y,z in samples:
   for label,offset,sign in [('deck',.001,-1),(u,-.001,1)]:
    o=bpy.data.objects[label];inv=o.matrix_world.inverted();ok,hit,_,_=o.ray_cast(inv@Vector((x,y,z+offset)),inv.to_3x3()@Vector((0,0,sign)));assert ok and abs((o.matrix_world@hit).z-z)<2e-6
 return rows
old=load('java-source.glb',False);jvm=load('java-edited.glb',True);desk=load('desktop-edited.glb',True)
for k in old:
 assert near(old[k]['pivot'],jvm[k]['pivot'])
 if k!='central':assert old[k]['tri']==jvm[k]['tri'] and abs(old[k]['vol']-jvm[k]['vol'])<1e-9
 else:assert old[k]['tri']!=jvm[k]['tri']
 if k=='deck':assert near(old[k]['material'],jvm[k]['material'])
 else:assert near(jvm[k]['material'],[.48,.53,.6,.9,.35])
for k in jvm:assert jvm[k]['tri']==desk[k]['tri'] and near(jvm[k]['pivot'],desk[k]['pivot']) and near(jvm[k]['material'],desk[k]['material'])
def clean(r):return {k:{x:y for x,y in v.items() if x!='tri'} for k,v in r.items()}
(D/'blender-actual-proof.json').write_text(json.dumps({'source':clean(old),'java_edited':clean(jvm),'desktop_edited':clean(desk),'contact_before':2,'contact_after':3,'jvm_desktop_exact_world_triangles':True,'untouched_deck_exact':True,'material_only_left_geometry_exact':True,'replacement_central_shape_changed':True},indent=2)+'\n')
print('BLENDER actual PASS old and edited GLB world triangles/genus/volume/pivots/material, contact edges 2→3; desktop and JVM equivalent; central geometry changed, deck and left geometry untouched',flush=True)
