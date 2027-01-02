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
def xyreal(r,x,y,margin=.05):
 h=half(r);x-=r['center'][0];y-=r['center'][1]
 if r['shape']=='box':ok=abs(x)<h[0]-margin and abs(y)<h[1]-margin
 else:ok=math.hypot(x,y)<h[0]*math.cos(math.pi/64)-margin
 for a in r['holes']:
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
  # A round extrusion's lateral extremum is tangent, not a planar face.
  need(all(rows[n]['shape']=='box' for n in q[:2]))
 return q[0],q[1],axis

def face_inside(r,q,axis):
 if axis==2:return xyreal(r,q[0],q[1])
 # Side face of a box. Through-holes are strictly internal to XY,
 # so the boundary face is solid; physical mesh is independently ray checked.
 lo,hi=bounds(r);return r['shape']=='box' and all(lo[i]+.05<q[i]<hi[i]-.05 for i in contact_axes(axis))

def world_point(pair,axis,coord):
 q=[0.,0.,0.];q[axis]=coord
 for i,v in zip(contact_axes(axis),pair):q[i]=v
 return q

def validate(spec):
 need(keys(spec,'parts contacts') and c.bounded_json(spec,16000) and type(spec['parts'])==list and 2<=len(spec['parts'])<=6 and type(spec['contacts'])==list and 1<=len(spec['contacts'])<=15)
 rows={}
 for r in spec['parts']:
  need(keys(r,'id shape dimensions center pivot material holes') and safe_name(r['id']) and r['id'] not in rows and r['shape'] in ('box','circle') and vector(r['dimensions'],3,.5,500) and vector(r['center'],3) and vector(r['pivot'],3) and vector(r['material'],5,0,100) and type(r['holes'])==list and len(r['holes'])<=5)
  w,d,h=r['dimensions'];need(r['shape']=='box' or w==d);need(all(vector(b,3) for b in bounds(r)))
  holes=[]
  for a in r['holes']:
   need(keys(a,'shape size xy') and a['shape'] in ('box','circle') and vector(a['size'],2,.5,490) and vector(a['xy'],2));u,v=a['size'];x,y=a['xy'];need(a['shape']=='box' or u==v)
   # Conservative rectangle entirely inside body, with .1cm margin; no tangent/shared holes.
   extent=[abs(x)+u/2,abs(y)+v/2];need((max(extent[0]/(w/2-.1),extent[1]/(d/2-.1))<1) if r['shape']=='box' else math.hypot(*extent)<w/2*math.cos(math.pi/64)-.1)
   for old in holes:need(any(abs(p-q)>s/2+t/2+.1 for p,q,s,t in zip(a['xy'],old['xy'],a['size'],old['size'])))
   holes.append(a)
  rows[r['id']]=r
 seen=set()
 for q in spec['contacts']:
  a,b,axis=contact_spec(q,rows);need((a,b) not in seen and (b,a) not in seen);seen.add((a,b))
  l,u=(bounds(rows[n]) for n in (a,b));need(abs(l[1][axis]-u[0][axis])<1e-8)
 for a,b in itertools.combinations(rows,2):
  aa,bb=bounds(rows[a]),bounds(rows[b]);need(not all(min(aa[1][i],bb[1][i])-max(aa[0][i],bb[0][i])>1e-8 for i in range(3)))
 # connected assembly; no unspecified attachment; no noncontacting island.
 reach={next(iter(rows))}
 for _ in rows:
  for a,b in seen:
   if a in reach or b in reach:reach.update((a,b))
 need(reach==set(rows));return rows

def objective(text,spec):
 rows=validate(spec);g={'schema':'bob.geometry.objective.1','request_sha':sha(text.encode()),'parts':{},'contacts':[]}
 for n,r in rows.items():
  lo,hi=bounds(r);w,d,h=r['dimensions'];center=r['center'];vol=(area(r['shape'],w,d)-sum(area(a['shape'],*a['size']) for a in r['holes']))*h/1e6;need(vol>1e-10)
  xy=next((p for p in grid(lo,hi) if xyreal(r,*p)),None);need(xy is not None)
  z=hi[2]+1;need(z<=500);rays=[{'origin':m([*xy,z]),'axis':2,'direction':-1,'distance':.01}]
  for a in r['holes']:rays.append({'origin':m([center[0]+a['xy'][0],center[1]+a['xy'][1],z]),'axis':2,'direction':-1,'distance':None})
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
  for o in r['holes']:
   x,y=o['xy'];u,v=o['size'];need(h+2<=500);pr.append({'form':'box' if o['shape']=='box' else 'cylinder','op':'difference','dimensions_cm':[u,v,h+2] if o['shape']=='box' else [h+2,u/2,u/2],'center_cm':[x,y,0]})
  checks=[]
  for q in g['parts'][n]['rays']:
   local=[round(100*x-y,10) for x,y in zip(q['origin'],r['center'])];checks.append({'origin_cm':local,'clear':q['distance'] is None,'distance_cm':0 if q['distance'] is None else q['distance']*100})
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
