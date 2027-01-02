"""Visual form compiler for closed geometry operations; no model/JSON recipe input."""
import math
from decimal import Decimal
import goal_contract068 as c
def need(x):
 if not x:raise ValueError("Nie potwierdziłem wymiarów i warunków modelu.")
def fields(x,keys):return isinstance(x,dict) and set(x)==set(keys.split())
def num(v,lo,hi):
 need(type(v) in (int,float) and math.isfinite(v) and lo<=v<=hi);return v
def cm(v,lo,hi):
 need(isinstance(v,list) and len(v)==3);return [float(Decimal(str(num(x,lo,hi)))/100) for x in v]
def compile_form(f):
 need(fields(f,"parts material min_cm max_cm holes checks") and isinstance(f["parts"],list) and 1<=len(f["parts"])<=6)
 m=f["material"];need(isinstance(m,list) and len(m)==5);m=[float(Decimal(str(num(x,0,100)))/100) for x in m]
 lo,hi=cm(f["min_cm"],-1500,1500),cm(f["max_cm"],-1500,1500);need(all(a<b for a,b in zip(lo,hi)))
 holes=f["holes"];need(type(holes)==int and 0<=holes<=20)
 shape=None;group=None;group_shapes=[];human=[];cost=0
 for i,p in enumerate(f["parts"]):
  need((fields(p,"form op dimensions_cm center_cm") or fields(p,"form op dimensions_cm center_cm axis")) and p["form"] in ("box","sphere","cylinder") and (p["op"]=="base" if i==0 else p["op"] in ("union","difference","intersection")))
  axis=p.get("axis",2);need("axis" not in p or type(axis) is int and axis in (0,1) and p["form"]=="cylinder" and p["op"] in ("base","difference"))
  d=p["dimensions_cm"];need(isinstance(d,list) and len(d)==3);need(axis==2 or p["op"]!="base" or d[1]==d[2]);position=cm(p["center_cm"],-500,500);form=p["form"];op=p["op"]
  if form=="box":s={"op":"box","size":cm(d,.5,500)};cost+=12
  elif form=="sphere":need(d[1:]==[0,0]);s={"op":"sphere","radius":float(Decimal(str(num(d[0],.5,250)))/100),"segments":32};cost+=2048
  else:s={"op":"cylinder","height":float(Decimal(str(num(d[0],.5,500)))/100),"radiusLow":float(Decimal(str(num(d[1],.5,250)))/100),"radiusHigh":float(Decimal(str(num(d[2],0,250)))/100),"segments":64};cost+=256
  need(cost<=16000)
  if axis!=2:s={"op":"rotate","shape":s,"value":[0,90,0] if axis==0 else [-90,0,0]}
  if any(position):s={"op":"translate","shape":s,"value":position}
  human.append(f"{i+1}. "+{"base":"Początek","union":"Dodaj","difference":"Wytnij","intersection":"Część wspólna"}[op]+" · "+{"box":"Prostopadłościan","sphere":"Kula","cylinder":"Walec/stożek"}[form]+f" {d} cm, środek {p['center_cm']} cm."+(f" Oś {'walca bazowego' if op=='base' else 'wycięcia'} {'XY'[axis]}." if axis!=2 else ""))
  if i==0:shape=s;continue
  if group!=op:
   if group is not None:shape={"op":group,"shapes":group_shapes}
   group=op;group_shapes=[shape]
  group_shapes.append(s)
 if group is not None:shape={"op":group,"shapes":group_shapes}
 rays=[];distances=[];need(isinstance(f["checks"],list) and 1<=len(f["checks"])<=8)
 for q in f["checks"]:
  need((fields(q,"origin_cm clear distance_cm") or fields(q,"origin_cm clear distance_cm axis")) and type(q["clear"]) is bool);axis=q.get("axis",2);need("axis" not in q or type(axis) is int and axis in (0,1));origin=cm(q["origin_cm"],-1500,1500);need(origin[axis]>=hi[axis])
  distance=None if q["clear"] else float(Decimal(str(num(q["distance_cm"],.05,3000)))/100)
  if q["clear"]:need(q["distance_cm"]==0)
  rays.append({"origin":origin,"axis":axis,"direction":-1,"hit":not q["clear"]});distances.append({"origin":origin,"axis":axis,"direction":-1,"distance":distance})
  human.append((f"Kontrola pionowo w dół od {q['origin_cm']} cm: " if axis==2 else f"Kontrola wzdłuż {'XY'[axis]} w stronę malejących współrzędnych od {q['origin_cm']} cm: ")+("wolny przelot." if distance is None else f"powierzchnia po {q['distance_cm']} cm (±1 mm)."))
 volmax=min(1000,math.prod(b-a for a,b in zip(lo,hi))+1e-6);need(volmax>1e-10)
 outcome={"geometry":{"schema":"bob.csg.1","units":"m","shape":shape,"material":{"baseColor":m[:3],"metallic":m[3],"roughness":m[4]}},"proof":{"bounds":[lo,hi],"genus":holes,"volume_range":[1e-10,volmax],"rays":rays}}
 # use canonical integer zero/whole-valued numbers matching Android source.
 def tidy(x):
  if type(x) is float and x.is_integer():return int(x)
  if isinstance(x,list):return [tidy(y) for y in x]
  if isinstance(x,dict):return {k:tidy(v) for k,v in x.items()}
  return x
 outcome=tidy(outcome);distances=tidy(distances)
 human.append(f"Materiał RGB/metaliczność/szorstkość {f['material']}%; oczekiwane granice {f['min_cm']}–{f['max_cm']} cm, otwory przelotowe {holes}.")
 human.append("Podgląd geometrii, nie zdjęcie. Bez internetu i zapisu w projekcie.")
 need(c.bounded_json(outcome,20000));return outcome,distances,"\n".join(human)
