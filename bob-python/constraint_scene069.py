"""Concise, local assembly compiler with grounded shared materials and geometric equations.
No category templates or estimated missing dimensions: derive only from stated constraints.
"""
import base64,hashlib,io,json,re,zipfile
from natural_chat import fold
from natural_composition066 import build as assembly
from scene_goal_facts068 import verification,UNSUPPORTED,Hold,need
from scene_host_compiler068 import EXTRA_UNSUPPORTED
import goal_contract068 as contract
from local_blender059 import prepare,current
N=r"[0-9]{1,3}(?:[.,][0-9]{1,2})?"
ID=r"[a-z][a-z0-9_]{0,19}"
MATS={"drewniany":("wood","brazowa"),"metalowy":("metal","szara"),"kamienny":("stone","szara"),"tkaninowy":("fabric","szara"),"drewna":("wood","brazowa"),"metalu":("metal","szara"),"kamienia":("stone","szara"),"tkaniny":("fabric","szara")}
COLORS={"bial":"biala","czarn":"czarna","szar":"szara","czerwon":"czerwona","niebiesk":"niebieska","zielon":"zielona","brazow":"brazowa","zolt":"zolta"}
ADJ={"drewnian":"wood","metalow":"metal","kamienn":"stone","tkaninow":"fabric"}
SHAPES={"blat":"bryla","podstawa":"bryla","polka":"bryla","platforma":"bryla","plyta":"bryla","deska":"bryla","belka":"bryla","podest":"bryla","prostopadloscian":"bryla","bryla":"bryla","walec":"walec","kula":"kula","kule":"kula","stozek":"stozek","stozka":"stozek","walca":"walec"}
HEAD=re.compile(rf"(?:chce|chcialbym|chcialabym|potrzebuje|zrob|stworz|zbuduj|wymodeluj|przygotuj) (?:mi )?(?:(drewniany|metalowy|kamienny|tkaninowy) )?(?:prosty )?model 3d(?: ({ID}))?(?: z (drewna|metalu|kamienia|tkaniny))?\s*:")
ROOT=re.compile(rf"({ID})(?: to ({'|'.join(SHAPES)}))?\s+(?:o wymiarach )?({N})\s*(?:x|×|na)\s*({N})\s*(?:(?:x|×|na)\s*({N})\s*cm|cm,?\s*grubosc ({N}) cm),?\s*(na ziemi|na podlodze|(?:gora|wierzch|spod) ({N}) cm (?:nad ziemia|nad podloga|od podlogi))")
LEGS=re.compile(rf"(?:cztery|4) (?:nogi|wsporniki|slupki)(?: o nazwie ({ID}))?\s+({N})\s*(?:x|×|na)\s*({N}) cm\s+(?:pod naroznikami|w naroznikach|pod czterema naroznikami) ({ID})\s+(?:do podlogi|do ziemi|od podlogi)(?:,?\s*(?:odsun|odstep) ({N}) cm(?: od krawedzi)?)?")
PAIR=re.compile(rf"(?:dwie|2) (?:plyty|scianki|deski)(?: o nazwie ({ID}))?\s+({N}) cm grubosci(?:,? i|,) ({N}) cm wysokosci\s+na calej (glebokosci|szerokosci) ({ID})\s+(po lewej i prawej stronie|z przodu i z tylu)(?:,?\s*(?:odsun|odstep) ({N}) cm(?: od krawedzi)?)?")
BRIDGE=re.compile(rf"({ID}) na obu ({ID}),?\s+(?:taka sama|tej samej) szerokosc(?:i)? i glebokosc(?:i)? (?:jak|co) ({ID}),?\s+grubosc ({N}) cm")
TOP=re.compile(rf"na (?:srodku )?({ID}) (?:postaw|dodaj|poloz|umiesc|ustaw) (?:(\w+) )?(?:(\w+) )?({'|'.join(SHAPES)})\b(?: o nazwie ({ID}))?\s*,?\s*(.+)")
TRIPLE=re.compile(rf"(?:o wymiarach )?({N})\s*(?:x|×|na)\s*({N})\s*(?:x|×|na)\s*({N}) cm")
CIRC=re.compile(rf"(?:o )?srednic[ay] ({N}) cm(?:,? i|,) (?:o )?wysokosci ({N}) cm")
SPHERE=re.compile(rf"(?:o )?srednic[ay] ({N}) cm")
ALIASES={"blatu":"blat","blacie":"blat","blatem":"blat","podstawy":"podstawa","podstawie":"podstawa","podstawa":"podstawa","polce":"polka","polki":"polka","platformie":"platforma","platformy":"platforma","bokach":"boki","bokow":"boki","plytach":"plyta","podestu":"podest","podescie":"podest","desce":"deska","belce":"belka","wspornikach":"wspornik","slupkach":"slupek"}
BAD="Nie utworzyłem modelu z więzów wymiarowych. Podaj wspólny materiał, podstawę i położenie, a brakujący wymiar tylko jako jednoznaczne powiązanie (np. nogi do podłogi, płyty na całej głębokości podstawy). Nie zgaduję niewskazanych wymiarów, nie pomijam nierozpoznanych szczegółów."
def f(x):return f"{x:.4f}".rstrip("0").rstrip(".") or "0"
def num(x):return float(x.replace(",","."))
def split(text):return [x.strip(" ,.!?") for x in re.split(r";|\.(?=\s|$)|,\s*(?:a\s+)?(?=(?:cztery|4|dwie|2)\s+(?:nogi|wsporniki|slupki|plyty|scianki|deski)\b|na\s+(?:srodku\s+)?[a-z0-9_]+\s+(?:postaw|dodaj|poloz|umiesc|ustaw)\b)",text) if x.strip(" ,.!?")]
def reference(word,known):
 if word in known:return word
 v=ALIASES.get(word)
 if v in known:return v
 raise Hold("unknown support reference")
def color_surface(words,defaults):
 surface,color=defaults;seen=set()
 for w in words:
  if not w:continue
  matches=[k for k in COLORS if w.startswith(k) and re.fullmatch(k+r"(?:a|e|y|i|ego|ej|ym|ych|u)?",w)]
  mats=[k for k in ADJ if re.fullmatch(k+r"(?:a|e|y|i|ego|ej|ym|ych|u)?",w)]
  if len(matches)==1 and "color" not in seen:color=COLORS[matches[0]];seen.add("color")
  elif len(mats)==1 and "mat" not in seen:surface=ADJ[mats[0]];seen.add("mat")
  else:raise Hold("unknown or conflicting part adjective")
 if "mat" in seen and "color" not in seen:color="brazowa" if surface=="wood" else "szara"
 return surface,color
def compile_goal(text,head,t):
 need(not UNSUPPORTED.search(t) and not EXTRA_UNSUPPORTED.search(t),"unsupported content")
 m1,m2=head[1],head[3];need(bool(m1)^bool(m2),"one shared material needed");default=MATS[m1 or m2]
 clauses=split(t[head.end():]);need(2<=len(clauses)<=8,"2–8 groups")
 rows=[];known={};facts=[];root=None
 def row(name,shape,dim,kind,args,surface,color,fact):
  need(name not in known and len(name)<=20 and all(1.5<=x<=400 for x in dim),"invalid size or duplicate group")
  rows.append((color,shape,name,*map(f,dim),kind,args,surface));known[name]={"shape":shape,"dims":dim,"kind":kind,"args":args}
  facts.append({"name":name,"source":fact,"dims_cm":list(dim),"relation":kind,"args":list(args),"surface":surface,"color":color})
 for i,s in enumerate(clauses):
  if i==0:
   m=ROOT.fullmatch(s);need(m is not None,"root footprint and height needed");name,shape=m[1],SHAPES.get(m[2] or m[1]);need(shape=="bryla","flat box root required")
   w,d,h=num(m[3]),num(m[4]),num(m[5] or m[6]);z=0 if m[8] is None else num(m[8])-(h if m[7].startswith(("gora","wierzch")) else 0)
   need(0<=z<=400,"invalid elevation");kind="ground" if z==0 else "raised"
   row(name,shape,(w,d,h),kind,() if z==0 else (f(z),),*default,s);root=name;known[name]["z"]=z
   continue
  m=LEGS.fullmatch(s)
  if m:
   name=m[1] or "noga";p=reference(m[4],known);need(p==root and known[p]["z"]>0,"root support must be raised")
   inset=num(m[5]) if m[5] else 0
   row(name,"bryla",(num(m[2]),num(m[3]),known[p]["z"]),"legs",(p,f(inset)),*default,s);continue
  m=PAIR.fullmatch(s)
  if m:
   name=m[1] or "boki";p=reference(m[5],known);w,d,h=known[p]["dims"];th,hh=num(m[2]),num(m[3]);axis="x" if m[6].startswith("po lewej") else "y"
   need((m[4]=="glebokosci")== (axis=="x"),"full span must match supporting axis")
   dims=(th,d,hh) if axis=="x" else (w,th,hh)
   row(name,"bryla",dims,"pair",(p,axis,f(num(m[7]) if m[7] else 0)),*default,s);continue
  m=BRIDGE.fullmatch(s)
  if m:
   name=m[1];p=reference(m[2],known);base=reference(m[3],known);need(known[p]["kind"]=="pair" and known[p]["args"][0]==base,"two supports must sit on referenced base")
   w,d,_=known[base]["dims"];row(name,"bryla",(w,d,num(m[4])),"bridge",(p,),*default,s);continue
  m=TOP.fullmatch(s);need(m is not None,"unsupported clause")
  p=reference(m[1],known);surface,color=color_surface((m[2],m[3]),default);shape=SHAPES[m[4]];name=m[5] or m[4];tail=m[6]
  dims=TRIPLE.fullmatch(tail)
  if dims:dim=tuple(num(x) for x in dims.groups())
  elif shape in ("walec","stozek") and (q:=CIRC.fullmatch(tail)):dim=(num(q[1]),num(q[1]),num(q[2]))
  elif shape=="kula" and (q:=SPHERE.fullmatch(tail)):dim=(num(q[1]),)*3
  else:raise Hold("complete dimension or explicit relation required")
  row(name,shape,dim,"top",(p,),surface,color,s)
 return rows,facts,default
def request(text):
 if not isinstance(text,str) or len(text)>1200:return None
 t=" ".join(fold(text).split()).rstrip(" .!?");m=HEAD.match(t)
 if not m or not(m[1] or m[3]):return None
 # Existing exact and valid prose routes remain authoritative.
 from absolute_model064 import request as absolute
 from relational_model065 import request as relative
 from composition_model066 import request as layout
 from natural_composition066 import request as natural
 from solid_boolean067 import request as solid
 from scene_host_compiler068 import request as prior_goal
 if any(req(text) is not None for req in (absolute,relative,layout)) or natural(text) or solid(text) or prior_goal(text):return None
 try:return compile_goal(text,m,t)
 except (Hold,ValueError,TypeError,KeyError,IndexError):return ()
def check_constraints(rows,recipe):
 from relational_model065 import COLORS as HEX
 from absolute_model064 import linear
 actual={p["name"]:p for p in recipe["parts"]};mats={m["id"]:m for m in recipe["materials"]};groups={}
 for color,shape,name,w,d,h,kind,args,surface in rows:
  w,d,h=map(float,(w,d,h));dims=(w,d,h)
  def one(label,x,y,z):
   p=actual.pop(label);m=mats[p["material"]]
   want=(x/100,y/100,(z+h/2)/100)
   need(all(abs(v-e)<1e-6 for v,e in zip(p["size"],[v/100 for v in dims])) and all(abs(v-e)<1e-6 for v,e in zip(p["position"],want)),"derived size/position differs")
   need(m["texture"]==surface and all(abs(v-linear(HEX[color][i:i+2]))<1e-7 for i,v in zip((0,2,4),m["color"])),"derived material differs")
   return (x,y,z,w,d,h)
  if kind in ("ground","raised"):groups[name]=[one(name,0,0,float(args[0]) if args else 0)]
  else:
   parent=groups[args[0]];x,y,z,pw,pd,ph=parent[0];top=z+ph
   if kind=="top":groups[name]=[one(name,x,y,top)]
   elif kind=="legs":
    need(abs(h-z)<1e-8,"support height differs");off=float(args[1]);ox=(pw-w)/2-off;oy=(pd-d)/2-off
    groups[name]=[one(name+"_"+str(j+1),x+sx*ox,y+sy*oy,0) for j,(sx,sy) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1)))]
   elif kind=="pair":
    axis=args[1];off=float(args[2]);offset=((pw-w)/2 if axis=="x" else (pd-d)/2)-off
    groups[name]=[one(name+"_"+str(j+1),x+(sign*offset if axis=="x" else 0),y+(sign*offset if axis=="y" else 0),top) for j,sign in enumerate((-1,1))]
   elif kind=="bridge":
    need(len(parent)==2,"bridge support count differs");a,b=parent
    need(abs(a[2]+a[5]-b[2]-b[5])<1e-8,"bridge supports differ")
    groups[name]=[one(name,(a[0]+b[0])/2,(a[1]+b[1])/2,a[2]+a[5])]
 need(not actual,"extra generated parts")
def handle(chat,text,cmd):
 chat.add("user",text)
 if not cmd:return chat.result(BAD)
 try:
  rows,facts,defaults=cmd;source=hashlib.sha256(text.encode()).hexdigest()
  need(request(text)==cmd,"changed source constraint plan")
  typed=["|".join([q[2],q[1],*q[3:7],",".join(q[7]),q[8],q[0]]) for q in rows]
  steps=[{"id":"derive","tool":"local_constraint_geometry","args":{"facts":[q["source"] for q in facts]},"effect":"local_read"},{"id":"build","tool":"local_assembly","args":{"rows":typed},"effect":"local_candidate"},{"id":"verify","tool":"inspect_local_glb","args":{"source_goal":source},"effect":"local_read"}]
  plan=contract.build(source,hashlib.sha256(b"no-project-local-candidate").hexdigest(),steps,network="none",max_steps=3);need(contract.valid_plan(plan),"invalid plan")
  r,png,blob,report=assembly(rows);check_constraints(rows,r);proof=verification("A",blob,r)
  # Recompute the request exactly before artifact release, and check recipe facts independently.
  need(request(text)==cmd and proof["parts"]==sum(4 if x[6]=="legs" else 2 if x[6]=="pair" else 1 for x in rows),"composition scope changed")
  anchor,_=prepare(chat,r);need(current(chat,anchor),"local recipe invalid")
  verified=[contract.step_result(steps[0],"verified",{"source_sha":source,"groups":len(rows)},"Source constraints checked"),contract.step_result(steps[1],"verified",{"artifact_sha256":proof["artifact_sha256"]},"Local candidate built"),contract.step_result(steps[2],"verified",proof,"Actual geometry and materials verified")]
  anchor["constraint_scene069"]={"source_sha":source,"plan_sha":plan["plan_sha"],"artifact_sha256":proof["artifact_sha256"],"model_invoked":False,"verified_steps":[x["id"] for x in verified]}
  return chat.result(f"Utworzyłem lokalny model 3D z więzów wymiarowych: {proof['parts']} części, {proof['triangles']} trójkątów. Wspólny materiał i naturalny domyślny kolor, wymiary wyliczone z relacji (podparcie do podłogi, pełna szerokość/głębokość, narożniki bez odsunięcia), jeżeli je wskazałeś. Sprawdziłem rzeczywistą geometrię i materiały; podgląd uproszczony, nie fotorealizm ani ocena nośności. ZIP zawiera GLB i edytowalną receptę. Bez AI i internetu.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(blob).decode())
 except (Hold,ValueError,TypeError,KeyError,IndexError,OSError,zipfile.BadZipFile,OverflowError):return chat.result(BAD)
