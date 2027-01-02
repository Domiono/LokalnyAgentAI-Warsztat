"""Isolated multi-solid candidate proof; no chat dispatch or natural-language authority."""
import hashlib,json,math,struct,itertools,re,subprocess
from pathlib import Path
from geometry_chat_pilot import valid,verify_mesh,json_exact,require,sha,ray_hit
import goal_contract068 as c
from scene_render066 import scene
EPS=1e-5
def vector(x):return isinstance(x,list) and len(x)==3 and all(type(a) in (int,float) and math.isfinite(a) and abs(a)<=5 for a in x)
def canonical(x):return c.canonical(x).encode()
def contact_axis(e):
 require(type(e)==dict and set(e) in ({'lower','upper','samples'},{'lower','upper','samples','axis'}),'contact fields')
 axis=e.get('axis',2);require('axis' not in e or type(axis)==int and axis in (0,1),'contact axis');return axis
def tangent_axes(axis):return tuple(i for i in range(3) if i!=axis)
def expect(p):
 require(set(p)=={'schema','parts','contacts'} and p['schema']=='bob.csg.assembly.proof.1','schema')
 require(len(canonical(p))<=65536,'plan size')
 require(type(p['parts'])==list and 2<=len(p['parts'])<=6,'parts')
 names=set();parts={}
 for s in p['parts']:
  require(set(s)=={'id','origin','pivot','approved'} and type(s['id'])==str and re.fullmatch('[a-z][a-z0-9_]{0,23}',s['id']) and s['id'] not in names,'part ID')
  require(vector(s['origin']) and vector(s['pivot']),'transform')
  valid(s['approved']);names.add(s['id']);parts[s['id']]=s
 require(type(p['contacts'])==list and len(p['contacts'])<=15,'contacts')
 edges=set()
 for e in p['contacts']:
  axis=contact_axis(e);i,j=tangent_axes(axis)
  require(e['lower'] in names and e['upper'] in names and e['lower']!=e['upper'],'contact names')
  pair=frozenset((e['lower'],e['upper']));require(pair not in edges,'duplicate contact');edges.add(pair)
  q=e['samples'];require(type(q)==list and 3<=len(q)<=5 and all(vector(x) for x in q),'contact samples')
  require(all(abs(x[axis]-q[0][axis])<EPS for x in q),'contact plane')
  area=max(abs((b[i]-a[i])*(d[j]-a[j])-(b[j]-a[j])*(d[i]-a[i])) for a,b,d in itertools.combinations(q,3));require(area>1e-6,'contact footprint')
 reached={next(iter(names))}
 while True:
  x=reached|set().union(*(e for e in edges if e&reached))
  if x==reached:break
  reached=x
 require(reached==names,'connected asserted contact graph')
 return parts
def surface_axis(v,f,q,axis):
 i,j=tangent_axes(axis);x,y=q[i],q[j];z=[]
 # Index the original vertices directly; no full mesh copy per side ray.
 for u0,u1,u2 in f:
  a,b,d=v[u0],v[u1],v[u2];det=(b[i]-a[i])*(d[j]-a[j])-(b[j]-a[j])*(d[i]-a[i])
  if abs(det)<1e-14:continue
  u=((x-a[i])*(d[j]-a[j])-(y-a[j])*(d[i]-a[i]))/det
  w=((b[i]-a[i])*(y-a[j])-(b[j]-a[j])*(x-a[i]))/det
  if u>=-1e-8 and w>=-1e-8 and u+w<=1+1e-8:z.append(a[axis]+u*(b[axis]-a[axis])+w*(d[axis]-a[axis]))
 return z
def surface_z(v,f,x,y):return surface_axis(v,f,(x,y,0),2)
def verified(plan,receipts):
 parts=expect(plan);require(set(receipts)==set(parts),'receipt set');actual={}
 for name,s in parts.items():
  g=s['approved']['geometry'];p=s['approved']['proof'];data=receipts[name]
  require(type(data)==bytes and 100<=len(data)<=2*1024*1024,'receipt size')
  q=json_exact(data);require(set(q)=={'schema','source_sha256','wasm_sha256','material','vertices','triangles','reported_volume'} and q['schema']=='bob.csg.receipt.1','receipt schema')
  v,f,m=verify_mesh(canonical(g),data)
  require(all(abs(a-b)<=EPS for a,b in zip(sum(m['bounds'],[]),sum(p['bounds'],[]))) and m['genus']==p['genus'] and p['volume_range'][0]<=m['volume']<=p['volume_range'][1],'semantic topology')
  require(all(ray_hit(v,f,r)==r['hit'] for r in p['rays']),'semantic rays')
  w=[tuple(a+b for a,b in zip(t,s['origin'])) for t in v];bounds=[[fn(q[i] for q in w) for i in range(3)] for fn in (min,max)]
  require(all(bounds[0][i]>=-5 and bounds[1][i]<=5 for i in range(3)),'scene world bounds')
  actual[name]=(v,f,w,bounds,m)
 require(sum(x[4]['triangles'] for x in actual.values())<=20000,'scene triangle budget')
 for a,b in itertools.combinations(actual.values(),2):
  require(any(min(a[3][1][i],b[3][1][i])-max(a[3][0][i],b[3][0][i])<=EPS for i in range(3)),'conservative positive AABB overlap')
 for e in plan['contacts']:
  l=actual[e['lower']];u=actual[e['upper']];axis=contact_axis(e)
  for q in e['samples']:
   z=q[axis];require(abs(l[3][1][axis]-z)<=EPS and abs(u[3][0][axis]-z)<=EPS,'contact bounds')
   zl=surface_axis(l[2],l[1],q,axis);zu=surface_axis(u[2],u[1],q,axis)
   require(zl and zu and abs(max(zl)-z)<=EPS and abs(min(zu)-z)<=EPS,'sample misses actual contact')
 return actual
def export(plan,receipts):
 actual=verified(plan,receipts);buf=bytearray();j={'asset':{'version':'2.0','generator':'Bob assembly proof'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'buffers':[],'bufferViews':[],'accessors':[]}
 for s in plan['parts']:
  name=s['id'];v,f,w,b,m=actual[name];pivot=s['pivot'];origin=s['origin'];i=len(j['nodes'])
  L=lambda t:[t[0],t[2],-t[1]]
  v2=[L([a-b for a,b in zip(q,pivot)]) for q in v];off=[a+b for a,b in zip(origin,pivot)]
  for values,fmt,target in ((v2,'f',34962),(f,'I',34963)):
   blob=struct.pack('<%d%s'%(3*len(values),fmt),*(a for q in values for a in q));j['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':len(blob),'target':target});buf.extend(blob)
  j['accessors'] += [{'bufferView':2*i,'componentType':5126,'count':len(v2),'type':'VEC3','min':[min(q[k] for q in v2) for k in range(3)],'max':[max(q[k] for q in v2) for k in range(3)]},{'bufferView':2*i+1,'componentType':5125,'count':len(f)*3,'type':'SCALAR'}]
  mat=s['approved']['geometry']['material'];j['materials'].append({'name':name+'_material','pbrMetallicRoughness':{'baseColorFactor':mat['baseColor']+[1],'metallicFactor':mat['metallic'],'roughnessFactor':mat['roughness']}})
  j['nodes'].append({'name':name,'mesh':i,'translation':L(off)});j['meshes'].append({'name':name,'primitives':[{'attributes':{'POSITION':2*i},'indices':2*i+1,'material':i}]});j['scenes'][0]['nodes'].append(i)
 j['buffers']=[{'byteLength':len(buf)}];jb=canonical(j);jb+=b' '*(-len(jb)%4)
 raw=struct.pack('<4sII',b'glTF',2,28+len(jb)+len(buf))+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(buf),b'BIN\0')+buf
 tris,metrics,_=scene(raw);require(len(tris)==sum(a[4]['triangles'] for a in actual.values()),'GLB independent triangle count')
 bounds=[[fn(a[3][b][i] for a in actual.values()) for i in range(3)] for b,fn in enumerate((min,max))]
 lo,hi=bounds;expected=[lo[0],lo[2],-hi[1],hi[0],hi[2],-lo[1]];require(all(abs(a-b)<EPS for a,b in zip(expected,metrics['lo']+metrics['hi'])),'GLB independent bounds')
 report={'plan_sha':sha(canonical(plan)),'glb_sha':sha(raw),'world_bounds_m':bounds,'parts':{n:{**a[4],'world_bounds_m':a[3]} for n,a in actual.items()},'contacts':plan['contacts'],'claims':('sampled axis-aligned geometric face contact only; conservative AABB occupancy; no structural strength' if any('axis' in e for e in plan['contacts']) else 'sampled vertical geometric contact only; conservative AABB occupancy; no structural strength')}
 return raw,report
