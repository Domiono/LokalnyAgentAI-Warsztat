"""Independent exact synthetic fixture GLB verification, no production geometry imports."""
import collections,hashlib,itertools,json,math,struct,sys
from pathlib import Path
TOL=2e-6

def close(a,b,t=TOL):return abs(a-b)<=t

def ray(v,f,axis,q):
 i,j=[x for x in range(3) if x!=axis];hits=[]
 for u,w,t in f:
  a,b,c=v[u],v[w],v[t];x,y=q[i],q[j];det=(b[i]-a[i])*(c[j]-a[j])-(b[j]-a[j])*(c[i]-a[i])
  if abs(det)<1e-14:continue
  k=((x-a[i])*(c[j]-a[j])-(y-a[j])*(c[i]-a[i]))/det;l=((b[i]-a[i])*(y-a[j])-(b[j]-a[j])*(x-a[i]))/det
  if k>=-1e-8 and l>=-1e-8 and k+l<=1+1e-8:hits.append(a[axis]+k*(b[axis]-a[axis])+l*(c[axis]-a[axis]))
 return hits

def audit(raw,fixture,after):
 assert 28<=len(raw)<=500000 and struct.unpack_from('<4sII',raw)==(b'glTF',2,len(raw));n,jtype=struct.unpack_from('<I4s',raw,12);assert jtype==b'JSON' and n%4==0;end=20+n;m,kind=struct.unpack_from('<I4s',raw,end);assert kind==b'BIN\0' and end+8+m==len(raw);j=json.loads(raw[20:end]);bin=raw[end+8:];assert j['asset']['version']=='2.0' and j['scene']==0 and j['scenes']==[{'nodes':list(range(len(fixture['spec']['parts'])))}] and len(j['nodes'])==len(j['meshes'])==len(j['materials'])==len(fixture['spec']['parts']) and j['buffers']==[{'byteLength':len(bin)}]
 assert len(j['accessors'])==len(j['bufferViews'])==2*len(fixture['spec']['parts'])
 def acc(i,typ,component,fmt,arity):
  a=j['accessors'][i];view=j['bufferViews'][a['bufferView']];assert a['type']==typ and a['componentType']==component and 'sparse' not in a and view['buffer']==0 and view.get('byteStride',arity*4)==arity*4;offset=view.get('byteOffset',0)+a.get('byteOffset',0);size=a['count']*arity*4;assert 0<=offset<=len(bin)-size and offset+size<=view.get('byteOffset',0)+view['byteLength'];return list(struct.iter_unpack('<'+fmt*arity,bin[offset:offset+size]))
 parts={};metrics={}
 for i,s in enumerate(fixture['spec']['parts']):
  node=j['nodes'][i];name=s['id'];assert set(node)=={'name','mesh','translation'} and node['name']==name and node['mesh']==i;mesh=j['meshes'][i];assert mesh['name']==name and len(mesh['primitives'])==1;prim=mesh['primitives'][0];assert prim['attributes']=={'POSITION':2*i} and prim['indices']==2*i+1 and prim['material']==i and prim.get('mode',4)==4
  v=acc(2*i,'VEC3',5126,'f',3);indices=acc(2*i+1,'SCALAR',5125,'I',1);flat=[x[0] for x in indices];assert len(flat)%3==0;f=[tuple(flat[k:k+3]) for k in range(0,len(flat),3)];assert all(len(set(a))==3 and min(a)>=0 and max(a)<len(v) for a in f);assert all(math.isfinite(x) for a in v for x in a)
  trans=node['translation'];center=s['center'];pivot=fixture['revision']['pivot'] if after and name==fixture['revision']['name'] else s['pivot'];mat=fixture['revision']['material'] if after and name==fixture['revision']['name'] else s['material'];expected_trans=[(center[0]+pivot[0])*.01,(center[2]+pivot[2])*.01,-(center[1]+pivot[1])*.01];assert all(close(a,b) for a,b in zip(trans,expected_trans))
  # glTF coordinates X,Y,Z = Bob X,Z,-Y; convert actual transformed vertices to source world axes.
  v=[(a[0]+trans[0],-(a[2]+trans[2]),a[1]+trans[1]) for a in v];bbox=[[fn(a[k] for a in v) for k in range(3)] for fn in (min,max)];exp=[[(x-y*.5)*.01 for x,y in zip(center,s['dimensions'])],[(x+y*.5)*.01 for x,y in zip(center,s['dimensions'])]];assert all(close(a,b) for a,b in zip(sum(bbox,[]),sum(exp,[]))),name
  edges=collections.Counter(tuple(sorted((a[k],a[(k+1)%3]))) for a in f for k in range(3));assert all(x==2 for x in edges.values()) and len({k for a in f for k in a})==len(v);genus=(2-len(v)+len(edges)-len(f))/2;assert genus==len(s['holes'])
  def volume(a,b,c):return (a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
  vol=abs(sum(volume(v[a],v[b],v[c]) for a,b,c in f));part_axis='xyz'.index(s.get('axis','z'));rad=s['dimensions'][next(k for k in range(3) if k!=part_axis)]/2;gross=math.prod(s['dimensions']) if s['shape']=='box' else 32*math.sin(math.tau/64)*rad**2*s['dimensions'][part_axis];expected_vol=(gross-sum((math.prod(h['size']) if h['shape']=='box' else 32*math.sin(math.tau/64)*(h['size'][0]/2)**2)*s['dimensions']['xyz'.index(h.get('axis','z'))] for h in s['holes']))*1e-6;assert close(vol,expected_vol,2e-8),(name,vol,expected_vol)
  pbr=j['materials'][i]['pbrMetallicRoughness'];assert all(close(a,b/100) for a,b in zip(pbr['baseColorFactor'][:3]+[pbr['metallicFactor'],pbr['roughnessFactor']],mat)) and pbr['baseColorFactor'][3]==1
  parts[name]=(v,f);metrics[name]={'bounds_m':bbox,'volume_m3':vol,'genus':genus,'triangles':len(f),'material':mat,'pivot':pivot,'mesh_sha_1um':hashlib.sha256(json.dumps(sorted(sorted(tuple(round(x,6) for x in v[k]) for k in a) for a in f),separators=(',',':')).encode()).hexdigest()}
 openings=[]
 for s in fixture['spec']['parts']:
  for h in s['holes']:
   axis='xyz'.index(h.get('axis','z'));tangent=[k for k in range(3) if k!=axis];p=[0.,0.,0.]
   for k,v in zip(tangent,h.get('uv',h.get('xy'))):p[k]=(s['center'][k]+v)*.01
   assert all(not ray(v,f,axis,p) for v,f in parts.values()),(axis,p)
   openings.append({'axis':axis,'point_m':p,'clear_all_components':True})
 assert sorted(o['axis'] for o in openings)==sorted('xyz'.index(h.get('axis','z')) for s in fixture['spec']['parts'] for h in s['holes'])
 solids=[]
 for control in fixture['solid_controls']:
  assert len(ray(*parts[control['name']],control['axis'],control['point_m']))>=2
  solids.append({'axis':control['axis'],'point_m':control['point_m'],'solid_actual':True})
 contacts=[]
 for e in fixture['independent_contacts']:
  axis=e['axis'];lower=parts[e['lower']];upper=parts[e['upper']]
  for q in e['samples_m']:
   a=ray(*lower,axis,q);b=ray(*upper,axis,q);assert a and b and close(max(a),q[axis]) and close(min(b),q[axis]);contacts.append({'axis':axis,'sample_m':q,'both_actual_faces':True})
 return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'parts':metrics,'contacts':contacts,'openings':openings,'solid_controls':solids,'after_revision':after}
if __name__=='__main__':
 p=Path(sys.argv[1]);fixture=json.loads(Path(sys.argv[2]).read_text());print(json.dumps(audit(p.read_bytes(),fixture,sys.argv[3]=='after'),sort_keys=True,indent=2))
