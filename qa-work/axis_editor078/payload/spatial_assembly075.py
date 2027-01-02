"""Host-only approved spatial descriptions to existing typed CSG, never model authority."""
import copy,math,re,itertools,dataclasses
from decimal import Decimal
import goal_contract068 as c
from geometry_desktop_review070 import need,sha

def keys(x,n):return type(x)==dict and set(x)==set(n.split())
def num(x,lo=-500,hi=500):return type(x) in (int,float) and math.isfinite(x) and lo<=x<=hi
def vector(x,n,lo=-500,hi=500):return type(x)==list and len(x)==n and all(num(a,lo,hi) for a in x)
def safe_name(s):return type(s)==str and bool(re.fullmatch('[a-z][a-z0-9_]{0,23}',s))
def m(v):return [float(Decimal(str(round(x,10)))/100) for x in v]
def half(r):return [x/2 for x in r['dimensions']]
def part_axis(r):
 return 2 if 'axis' not in r else ('x','y').index(r['axis'])
def hole_axis(a):
 return 2 if 'axis' not in a else ('x','y').index(a['axis'])
def hole_uv(a):return a['xy'] if 'axis' not in a else a['uv']
def hole_tangents(axis):return tuple(i for i in range(3) if i!=axis)
def hole_aabb(r,a):
 axis=hole_axis(a);uv=hole_tangents(axis);lo=[-x for x in half(r)];hi=half(r)
 for i,p,w in zip(uv,hole_uv(a),a['size']):lo[i]=p-w/2;hi[i]=p+w/2
 return lo,hi
def clear_face_holes(r,q,axis,margin=.05):
 # Only holes normal to the inspected face can open on that face; all other
 # holes are strictly interior to its normal-coordinate boundary.
 uv=hole_tangents(axis)
 for a in r['holes']:
  if hole_axis(a)!=axis:continue
  dx,dy=[q[i]-r['center'][i]-p for i,p in zip(uv,hole_uv(a))];w,d=[z/2 for z in a['size']]
  if a['shape']=='circle':ok=math.hypot(dx,dy)>w+margin
  else:ok=abs(dx)>w+margin or abs(dy)>d+margin
  if not ok:return False
 return True
def xyreal(r,x,y,margin=.05):
 h=half(r);x-=r['center'][0];y-=r['center'][1]
 if r['shape']=='box':ok=abs(x)<h[0]-margin and abs(y)<h[1]-margin
 else:ok=math.hypot(x,y)<h[0]*math.cos(math.pi/64)-margin
 for a in r['holes']:
  if hole_axis(a)!=2:continue
  dx,dy=x-a['xy'][0],y-a['xy'][1];w,d=[z/2 for z in a['size']]
  if a['shape']=='circle':ok=ok and math.hypot(dx,dy)>w+margin
  else:ok=ok and (abs(dx)>w+margin or abs(dy)>d+margin)
 return ok

def bounds(r):return [[a+s*b for a,b in zip(r['center'],half(r))] for s in (-1,1)]
def grid(lo,hi):
 for i,j in itertools.product((.2,.35,.5,.65,.8),repeat=2):yield [lo[0]+i*(hi[0]-lo[0]),lo[1]+j*(hi[1]-lo[1])]
def area(shape,w,d):return w*d if shape=='box' else 32*math.sin(math.tau/64)*(w/2)**2

def contact_axes(axis):return tuple(i for i in range(3) if i!=axis)
def contact_spec(q,rows):
 need(type(q)==list and len(q) in (2,3) and all(safe_name(n) and n in rows for n in q[:2]) and q[0]!=q[1])
 axis=2
 if len(q)==3:
  need(type(q[2])==str and q[2] in ('x','y'));axis=('x','y').index(q[2])
 # A round extrusion's radial extremum is tangent, never a planar face.
 need(all(rows[n]['shape']=='box' or part_axis(rows[n])==axis for n in q[:2]))
 return q[0],q[1],axis

def face_inside(r,q,axis):
 if r['shape']=='circle':
  if part_axis(r)!=axis:return False
  if axis==2:return xyreal(r,q[0],q[1])
  uv=hole_tangents(axis);radius=r['dimensions'][uv[0]]/2;delta=[q[i]-r['center'][i] for i in uv]
  return math.hypot(*delta)<radius*math.cos(math.pi/64)-.05 and clear_face_holes(r,q,axis)
 if axis==2:return xyreal(r,q[0],q[1])
 # Side face of a box; exclude every opening normal to this face.
 # Physical mesh is independently ray checked after the worker.
 lo,hi=bounds(r);return r['shape']=='box' and all(lo[i]+.05<q[i]<hi[i]-.05 for i in contact_axes(axis)) and clear_face_holes(r,q,axis)

def world_point(pair,axis,coord):
 q=[0.,0.,0.];q[axis]=coord
 for i,v in zip(contact_axes(axis),pair):q[i]=v
 return q

def validate(spec):
 need(keys(spec,'parts contacts') and c.bounded_json(spec,16000) and type(spec['parts'])==list and 2<=len(spec['parts'])<=6 and type(spec['contacts'])==list and 1<=len(spec['contacts'])<=15)
 rows={}
 for r in spec['parts']:
  need((keys(r,'id shape dimensions center pivot material holes') or keys(r,'id shape dimensions center pivot material holes axis')) and safe_name(r['id']) and r['id'] not in rows and r['shape'] in ('box','circle') and vector(r['dimensions'],3,.5,500) and vector(r['center'],3) and vector(r['pivot'],3) and vector(r['material'],5,0,100) and type(r['holes'])==list and len(r['holes'])<=5)
  if 'axis' in r:need(type(r['axis']) is str and r['axis'] in ('x','y') and r['shape']=='circle')
  w,d,h=r['dimensions'];pa=part_axis(r);cross=hole_tangents(pa);need(r['shape']=='box' or r['dimensions'][cross[0]]==r['dimensions'][cross[1]]);need(all(vector(b,3) for b in bounds(r)))
  holes=[]
  for a in r['holes']:
   need(keys(a,'shape size xy') or keys(a,'shape size axis uv'))
   if 'axis' in a:need(type(a['axis']) is str and a['axis'] in ('x','y'))
   need(a['shape'] in ('box','circle') and vector(a['size'],2,.5,490) and vector(hole_uv(a),2));u,v=a['size'];x,y=hole_uv(a);axis=hole_axis(a);uv=hole_tangents(axis);need(a['shape']=='box' or u==v);need(r['shape']=='box' or axis==pa)
   # Conservative rectangle entirely inside the face, with .1cm margin.
   extent=[abs(x)+u/2,abs(y)+v/2];need((max(extent[0]/(r['dimensions'][uv[0]]/2-.1),extent[1]/(r['dimensions'][uv[1]]/2-.1))<1) if r['shape']=='box' else math.hypot(*extent)<r['dimensions'][cross[0]]/2*math.cos(math.pi/64)-.1)
   for old in holes:
    if hole_axis(old)==axis:need(any(abs(p-q)>s/2+t/2+.1 for p,q,s,t in zip(hole_uv(a),hole_uv(old),a['size'],old['size'])))
    else:
     aa,bb=hole_aabb(r,a),hole_aabb(r,old);need(any(min(aa[1][i],bb[1][i])-max(aa[0][i],bb[0][i])<-.1 for i in range(3)))
   holes.append(a)
  rows[r['id']]=r
 seen=set()
 for q in spec['contacts']:
  a,b,axis=contact_spec(q,rows);need((a,b) not in seen and (b,a) not in seen);seen.add((a,b))
  l,u=(bounds(rows[n]) for n in (a,b));need(abs(l[1][axis]-u[0][axis])<1e-8)
 for a,b in itertools.combinations(rows,2):
  aa,bb=bounds(rows[a]),bounds(rows[b]);need(not all(min(aa[1][i],bb[1][i])-max(aa[0][i],bb[0][i])>1e-8 for i in range(3)))
 # A new side opening may not be capped by an immediately adjacent part,
 # even if other valid contact witnesses exist on the remaining solid face.
 # Conservative aperture AABB: aligned/composite bores are not inferred.
 # Old vertical-hole behavior remains byte-compatible.
 for n,r in rows.items():
  lo,hi=bounds(r)
  for hole in r['holes']:
   axis=hole_axis(hole)
   if axis==2:continue
   uv=hole_tangents(axis);a,b=hole_aabb(r,hole);a=[x+y for x,y in zip(a,r['center'])];b=[x+y for x,y in zip(b,r['center'])]
   for name,other in rows.items():
    if n==name:continue
    l,u=bounds(other)
    if abs(hi[axis]-l[axis])<1e-8 or abs(lo[axis]-u[axis])<1e-8:
     need(not all(min(b[i],u[i])-max(a[i],l[i])>-.05 for i in uv))
 # connected assembly; no unspecified attachment; no noncontacting island.
 reach={next(iter(rows))}
 for _ in rows:
  for a,b in seen:
   if a in reach or b in reach:reach.update((a,b))
 need(reach==set(rows));return rows

def objective(text,spec):
 rows=validate(spec);g={'schema':'bob.geometry.objective.1','request_sha':sha(text.encode()),'parts':{},'contacts':[]}
 for n,r in rows.items():
  lo,hi=bounds(r);w,d,h=r['dimensions'];center=r['center']
  # Retain exact old arithmetic for legacy Z-only plans.
  sideways=sorted({hole_axis(a) for a in r['holes'] if hole_axis(a)!=2})
  pa=part_axis(r)
  if pa==2:
   vol=((area(r['shape'],w,d)-sum(area(a['shape'],*a['size']) for a in r['holes']))*h/1e6 if not sideways else (area(r['shape'],w,d)*h-sum(area(a['shape'],*a['size'])*r['dimensions'][hole_axis(a)] for a in r['holes']))/1e6);need(vol>1e-10)
   xy=next((p for p in grid(lo,hi) if xyreal(r,*p)),None);need(xy is not None)
   z=hi[2]+1;need(z<=500);rays=[{'origin':m([*xy,z]),'axis':2,'direction':-1,'distance':.01}]
  else:
   uv=hole_tangents(pa);vol=(area('circle',*[r['dimensions'][i] for i in uv])-sum(area(a['shape'],*a['size']) for a in r['holes']))*r['dimensions'][pa]/1e6;need(vol>1e-10)
   pair=next((p for p in grid([lo[i] for i in uv],[hi[i] for i in uv]) if face_inside(r,world_point(p,pa,hi[pa]),pa)),None);need(pair is not None and hi[pa]+1<=500)
   rays=[{'origin':m(world_point(pair,pa,hi[pa]+1)),'axis':pa,'direction':-1,'distance':.01}]
  for a in r['holes']:
   axis=hole_axis(a);uv=hole_tangents(axis);coord=hi[axis]+1;need(coord<=500);pair=[center[i]+v for i,v in zip(uv,hole_uv(a))]
   rays.append({'origin':m(world_point(pair,axis,coord)),'axis':axis,'direction':-1,'distance':None})
  for axis in sideways:
   if axis==pa:continue
   uv=hole_tangents(axis);pair=next((p for p in grid([lo[i] for i in uv],[hi[i] for i in uv]) if face_inside(r,world_point(p,axis,hi[axis]),axis)),None);need(pair is not None and hi[axis]+1<=500)
   rays.append({'origin':m(world_point(pair,axis,hi[axis]+1)),'axis':axis,'direction':-1,'distance':.01})
  need(len(rays)<=8)
  g['parts'][n]={'world_bounds':[m(lo),m(hi)],'pivot':m([a+b for a,b in zip(center,r['pivot'])]),'material':m(r['material']),'genus':len(r['holes']),'volume_range':[vol*(1-1e-5),vol*(1+1e-5)],'rays':rays}
 for link in spec['contacts']:
  a,b,axis=contact_spec(link,rows);uv=contact_axes(axis);l,u=bounds(rows[a]),bounds(rows[b])
  lo=[max(l[0][i],u[0][i]) for i in uv];hi=[min(l[1][i],u[1][i]) for i in uv];need(all(x<y for x,y in zip(lo,hi)))
  coord=l[1][axis];candidates=[p for p in grid(lo,hi) if all(face_inside(rows[n],world_point(p,axis,coord),axis) for n in (a,b))]
  triangle=lambda q:abs((q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[1][1]-q[0][1])*(q[2][0]-q[0][0]))
  best=max(itertools.combinations(candidates,3),key=triangle,default=None);need(best is not None)
  if axis!=2:need(triangle(best)>.01)
  # Legacy Z contacts keep identical canonical schema and coordinate order.
  contact={'lower':a,'upper':b,'samples':[m(world_point(p,axis,coord)) for p in best]}
  if axis!=2:contact['axis']=axis
  g['contacts'].append(contact)
 return g

def candidate(spec,g):
 rows=validate(spec);a=[]
 for n,r in rows.items():
  w,d,h=r['dimensions'];hsize=half(r);pr=[{'form':'box' if r['shape']=='box' else 'cylinder','op':'base','dimensions_cm':[w,d,h] if r['shape']=='box' else [h,w/2,w/2],'center_cm':[0,0,0]}]
  pa=part_axis(r)
  if pa!=2:
   uv=hole_tangents(pa);pr[0]['dimensions_cm']=[r['dimensions'][pa],r['dimensions'][uv[0]]/2,r['dimensions'][uv[1]]/2];pr[0]['axis']=pa
  for o in r['holes']:
   axis=hole_axis(o);uv=hole_tangents(axis);u,v=o['size'];length=r['dimensions'][axis]+2;need(length<=500);center=[0,0,0];dims=[0,0,0];dims[axis]=length
   for i,x,y in zip(uv,hole_uv(o),o['size']):center[i]=x;dims[i]=y
   cut={'form':'box' if o['shape']=='box' else 'cylinder','op':'difference','dimensions_cm':dims if o['shape']=='box' else [length,u/2,u/2],'center_cm':center}
   if axis!=2 and o['shape']=='circle':cut['axis']=axis
   pr.append(cut)
  checks=[]
  for q in g['parts'][n]['rays']:
   local=[round(100*x-y,10) for x,y in zip(q['origin'],r['center'])];check={'origin_cm':local,'clear':q['distance'] is None,'distance_cm':0 if q['distance'] is None else q['distance']*100}
   if q['axis']!=2:check['axis']=q['axis']
   checks.append(check)
  a.append({'name':n,'origin_cm':r['center'],'pivot_cm':r['pivot'],'form':{'parts':pr,'material':r['material'],'min_cm':[-x for x in hsize],'max_cm':hsize,'holes':len(r['holes']),'checks':checks}})
 return {'assembly':a,'contacts':[{**{'lower':e['lower'],'upper':e['upper'],'samples_cm':[[round(100*z,10) for z in p] for p in e['samples']]},**({'axis':e['axis']} if 'axis' in e else {})} for e in g['contacts']]}

@dataclasses.dataclass(frozen=True)
class Review075:
 goal_sha:str;scope:str;spec:bytes;objective:bytes;form:bytes;digest:str

def prepare(text,scope,spec,*,host_confirmed=False):
 need(host_confirmed is True and type(text)==str and 1<=len(text)<=2000 and type(scope)==str and re.fullmatch('[0-9a-f]{64}',scope));spec=copy.deepcopy(spec);g=objective(text,spec);f=candidate(spec,g);s,o,b=(c.canonical(x).encode() for x in (spec,g,f));h=sha(text.encode());return Review075(h,scope,s,o,b,sha(c.canonical([h,scope,sha(s),sha(o),sha(b)]).encode()))


def strict_plan(review,text,scope):
 import json
 from assembly_review071 import compile_assembly
 from assembly_mesh071 import expect
 need(type(review)==Review075 and review.scope==scope and review.goal_sha==sha(text.encode()))
 fresh=prepare(text,scope,json.loads(review.spec),host_confirmed=True);need(fresh==review)
 g=json.loads(review.objective);f=json.loads(review.form);p,checks,summary=compile_assembly(f)
 for part in p['parts']:
  a=part['approved'];w=g['parts'][part['id']];proof=a['proof'];world=[[x+y for x,y in zip(b,part['origin'])] for b in proof['bounds']];m=a['geometry']['material'];need(all(abs(x-y)<=1e-8 for x,y in zip(sum(world,[]),sum(w['world_bounds'],[]))) and all(abs(x+y-z)<=1e-8 for x,y,z in zip(part['origin'],part['pivot'],w['pivot'])) and m['baseColor']+[m['metallic'],m['roughness']]==w['material'] and proof['genus']==w['genus'])
  proof['volume_range']=w['volume_range'];local=checks[part['id']];need(len(local)==len(w['rays']))
  for l,r in zip(local,w['rays']):need(l['distance']==r['distance'] and l['axis']==r['axis'] and l['direction']==r['direction'] and all(abs(x+y-z)<=1e-8 for x,y,z in zip(l['origin'],part['origin'],r['origin'])))
 need(c.digest(p['contacts'])==c.digest(g['contacts']));expect(p)
 return p,checks,summary,f
