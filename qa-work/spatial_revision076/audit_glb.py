"""Standalone independent mesh/topology/material/pivot/contact audit of actual JVM/native GLBs."""
import struct,json,hashlib,math
from collections import Counter,defaultdict
def audit(raw,revised):
 assert 28<=len(raw)<=6*1024*1024 and struct.unpack_from('<4sII',raw)==(b'glTF',2,len(raw))
 jn,jt=struct.unpack_from('<I4s',raw,12);assert jt==b'JSON';j=json.loads(raw[20:20+jn]);bn,bt=struct.unpack_from('<I4s',raw,20+jn);assert bt==b'BIN\0' and 28+jn+bn==len(raw);data=raw[28+jn:]
 assert [n['name'] for n in j['nodes']]==['czesc1','czesc2'] and len(j['meshes'])==len(j['materials'])==2 and j['scenes']==[{'nodes':[0,1]}]
 results=[];meshes=[]
 def surf(v,f,x,y):
  z=[]
  for a,b,c in f:
   A,B,C=(v[i] for i in (a,b,c));d=(B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1])
   if abs(d)<1e-14:continue
   u=((B[1]-C[1])*(x-C[0])+(C[0]-B[0])*(y-C[1]))/d;w=((C[1]-A[1])*(x-C[0])+(A[0]-C[0])*(y-C[1]))/d
   if min(u,w,1-u-w)>=-1e-8:z.append(u*A[2]+w*B[2]+(1-u-w)*C[2])
  return z
 for i in range(2):
  node=j['nodes'][i];assert node['mesh']==i and set(node)=={'name','mesh','translation'}
  trans=node['translation'];t=(trans[0],-trans[2],trans[1]);assert max(abs(a-b) for a,b in zip(t,(0,0,.04*i)))<2e-6
  prim=j['meshes'][i]['primitives'];assert prim==[{'attributes':{'POSITION':2*i},'indices':2*i+1,'material':i}]
  a,b=j['accessors'][2*i:2*i+2];av,bv=(j['bufferViews'][q['bufferView']] for q in (a,b));assert a['componentType']==5126 and a['type']=='VEC3' and b['componentType']==5125 and b['type']=='SCALAR' and b['count']%3==0
  assert av['byteLength']==a['count']*12 and bv['byteLength']==b['count']*4
  vv=struct.unpack_from('<'+'f'*3*a['count'],data,av['byteOffset']);tri=struct.unpack_from('<'+'I'*b['count'],data,bv['byteOffset']);v=[(x+t[0],-z+t[1],y+t[2]) for x,y,z in zip(vv[::3],vv[1::3],vv[2::3])];f=list(zip(tri[::3],tri[1::3],tri[2::3]))
  ed=Counter();adj=defaultdict(set);vol=0
  for x,y,z in f:
   assert len({x,y,z})==3 and 0<=min(x,y,z)<=max(x,y,z)<len(v);A,B,C=(v[k] for k in (x,y,z));ab=[B[k]-A[k] for k in range(3)];ac=[C[k]-A[k] for k in range(3)];n=[ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]];assert sum(q*q for q in n)>1e-20;vol+=sum(A[k]*n[k] for k in range(3))/6
   for u,w in ((x,y),(y,z),(z,x)):ed[u,w]+=1;adj[u].add(w);adj[w].add(u)
  assert all(q==1 and ed[w,u]==1 for (u,w),q in ed.items());seen={0};stack=[0]
  while stack:
   for x in adj[stack.pop()]-seen:seen.add(x);stack.append(x)
  assert len(seen)==len(v)
  genus=1-(len(v)-len(ed)//2+len(f))//2;hole=i==1 and revised;assert genus==int(hole);w=.26 if hole else .30;want=(w*.20-(32*math.sin(math.tau/64)*.02**2 if hole else 0))*.04;assert abs(vol-want)<=want*2e-5
  lo=[min(q[k] for q in v) for k in range(3)];hi=[max(q[k] for q in v) for k in range(3)];assert max(abs(a-b) for a,b in zip(lo+hi,[-w/2,-.10,.04*i,w/2,.10,.04*(i+1)]))<2e-6
  mat=j['materials'][i]['pbrMetallicRoughness'];assert mat=={'baseColorFactor':[.37,.52,.63,1],'metallicFactor':.12,'roughnessFactor':.70}
  assert bool(surf(v,f,0,0)) != hole and abs(max(surf(v,f,.08,.04))-hi[2])<2e-6
  fingerprint=hashlib.sha256(data[av['byteOffset']:av['byteOffset']+av['byteLength']]+data[bv['byteOffset']:bv['byteOffset']+bv['byteLength']]+json.dumps([node,mat],sort_keys=True).encode()).hexdigest()
  results.append({'id':node['name'],'volume':vol,'genus':genus,'triangles':len(f),'bounds':lo+hi,'material_mesh_pose_sha256':fingerprint});meshes.append((v,f))
 for x,y in [(-.08,-.05),(.08,-.05),(0,.06)]:
  assert abs(max(surf(*meshes[0],x,y))-.04)<2e-6 and abs(min(surf(*meshes[1],x,y))-.04)<2e-6
 return {'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'parts':results,'contact_pairs':3,'revised':revised}
if __name__=='__main__':
 import sys,pathlib
 p=pathlib.Path(sys.argv[1]);before=audit((p/'before.glb').read_bytes(),False);after=audit((p/'after.glb').read_bytes(),True);assert before['parts'][0]['material_mesh_pose_sha256']==after['parts'][0]['material_mesh_pose_sha256']
 print(json.dumps({'actual_managed_glb_audit':True,'before':before,'after':after},sort_keys=True))
