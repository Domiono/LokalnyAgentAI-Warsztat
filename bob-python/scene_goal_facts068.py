"""Local source-fact 3D goal verification. No model or global tool authority.

Typed layout operations and source-number indices are independently validated, never executable code.
Independent source constraints and existing geometry validators gate local output.
"""
import base64,collections,hashlib,io,json,math,re,struct,time,zipfile
from pathlib import Path
import sys
from natural_chat import fold
from natural_composition066 import build as assembly_build
from solid_boolean067 import build as csg_build
from glb_scene060 import inspect
from glb_pbr_bind_fixture065 import parse
from png_alpha056 import decode
N=re.compile(r"(?<![a-z0-9])(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)(?![a-z0-9])")
COUNT={"dwa":2,"dwie":2,"trzy":3,"cztery":4,"piec":5,"szesc":6,"siedem":7,"osiem":8}
SHAPES={"bryla":r"\b(?:prostopadloscian\w*|plyt\w*|des[kc]\w*|bryl\w*|szescian\w*|nog[aię]\w*|podstawe)\b","walec":r"\bwal(?:ec|c\w*)\b","kula":r"\bkul\w*\b","stozek":r"\bstoz\w*\b"}
COLORS={"biala":"bial","czarna":"czarn","szara":"szar","czerwona":"czerwon","niebieska":"niebiesk","zielona":"zielon","brazowa":"brazow","zolta":"zolt"}
MATS={"wood":r"drewn|dab|deb|sosn","metal":r"metal|stal|alumini","stone":r"kamien|granit","fabric":r"tkanin"}
# Only benign explicitly requested local geometry; no implicit side effects.
UNSUPPORTED=re.compile(r"\b(?:nie|bez|napis\w*|tekst\w*|logo|zaokragl\w*|ukos\w*|pochyl\w*|obrot\w*|zdjec\w*|fotoreal\w*|film\w*|animac\w*|kod\w*|program\w*|github\w*|bajk\w*|pistolet\w*|bron\w*|karabin\w*|rakiet\w*|missile\w*|dron\w*|amunicj\w*)\b|https?://",re.I)
class Hold(ValueError):pass
def need(test,msg):
 if not test:raise Hold(msg)
def get_number(t):return float(t.replace(",","."))
def source_number(tokens,i):
 need(1<=i<=len(tokens),"number index absent in source")
 return tokens[i-1]
def choose(mapping,t):
 found=[k for k,p in mapping.items() if re.search(p,t)]
 return found[0] if len(found)==1 else None
def source(text):
 t=" ".join(fold(text).split()).strip()
 need(len(t)<=1200 and re.search(r"\b(?:model\w*|bryl\w*)\b.*\b3d\b|\b3d\b.*\b(?:model\w*|bryl\w*)\b",t),"explicit local 3D goal required")
 need(not UNSUPPORTED.search(t),"unsupported, negated or mixed action")
 lines=[v.strip(" .!?") for v in re.split(r"\.(?=\s|$)\s*|;\s*",t) if v.strip(" .!?")]
 need(3<=len(lines)<=7,"describe each part or operation in a separate clause")
 need(not N.search(lines[0].replace("3d","")),"goal header must not contain unassigned dimensions")
 clauses=lines[1:]
 rows=[]
 for i,s in enumerate(clauses,1):
  nums=[]
  # Number x number e.g. 80x40x5 needs explicit boundary normalization.
  ss=re.sub(r"(?<=\d)x(?=\d)"," x ",s)
  for m in N.finditer(ss):nums.append((m.start(),get_number(m[1])))
  for word,n in COUNT.items():
   for m in re.finditer(r"\b"+word+r"\b",ss):nums.append((m.start(),float(n)))
  nums.sort();values=[x[1] for x in nums]
  need(1<=len(values)<=8,"missing or excessive numeric evidence")
  shape=choose(SHAPES,s);color=choose({k:r"\b"+v for k,v in COLORS.items()},s);surfaces=[k for k,p in MATS.items() if re.search(p,s)]
  need(len(surfaces)<=1,"ambiguous material");mat=surfaces[0] if surfaces else "solid"
  label_match=re.search(r"\b(?:o nazwie|nazwij|nazwa) ([a-z0-9_]{1,20})\b",s)
  label=label_match[1] if label_match else "p"+str(i)
  rows.append({"i":i,"text":ss,"tokens":values,"shape":shape,"color":color,"surface":mat,"label":label})
 # The host accepts clearly described CSG or clearly described parts; model chooses plan and data roles.
 csg=any(re.search(r"\b(?:wytnij|wyciecie|wneke|otwor|odejmij|wydraz)\b",r["text"]) for r in rows)
 if csg:need(not any(r["color"] or r["surface"]!="solid" for r in rows),"CSG material detail not supported in this prototype")
 else:need(all(r["shape"] and r["color"] for r in rows),"each part requires a recognized primitive and explicit colour")
 need(len({r["label"] for r in rows})==len(rows),"duplicate labels")
 return {"goal_sha":hashlib.sha256(text.encode()).hexdigest(),"goal":lines[0],"rows":rows,"csg":csg}
# Local evidence-based dimension proof. Triple positional dimensions are width/depth/height.
def num_indices(r,keys):
 s=r["text"];vals=r["tokens"]
 def one(k):
  q=re.search(rf"\b(?:{k})\w*\s*(?::|=|na)?\s*(-?\d+(?:[.,]\d+)?)\s*cm\b",s)
  if not q:q=re.search(rf"(-?\d+(?:[.,]\d+)?)\s*cm\s+(?:{k})\w*\b",s)
  if q:return get_number(q[1])
  return None
 typed=[one(k) for k in keys]
 if all(x is not None for x in typed):return typed
 q=re.search(r"(\d+(?:[.,]\d+)?)\s*(?:x|×|na)\s*(\d+(?:[.,]\d+)?)\s*(?:x|×|na)\s*(\d+(?:[.,]\d+)?)\s*cm",s)
 if q and len(keys)==3:return [get_number(x) for x in q.groups()]
 if r["shape"]=="walec" or r["shape"]=="stozek":
  d,h=one("srednic"),one("wysok")
  if d is not None and h is not None:return [d,d,h]
 if r["shape"]=="kula":
  d=one("srednic")
  if d is not None:return [d,d,d]
 raise Hold("source lacks independently verifiable dimension roles")
def verify_dimensions(r,ids):
 values=[source_number(r["tokens"],i) for i in ids]
 expected=num_indices(r,("szerok","glebok","wysok|grub"))
 need(values==expected,"dimension roles differ from source")
 return values
def reference(r,previous):
 # Name refs are evidence from the source; plain pronouns mean immediate previous item.
 def named(x):
  label=x["label"];forms=re.escape(label)+r"(?:a|u|ie|em|y|ach)?"
  if label.endswith("a"):forms+="|"+re.escape(label[:-1])+r"(?:y|ie|e|a|ach|om)"
  return label!="p"+str(x["i"]) and re.search(r"\b(?:"+forms+r")\b",r["text"])
 refs=[x["i"] for x in previous if named(x)]
 if len(refs)==1:return refs[0]
 if len(refs)==0 and re.search(r"\b(?:niej|nim|nich|niego|niej|niej|tej podstawie|tym elemencie|powyzej|na ostatniej|na ostatnim)\b",r["text"]) and previous:return previous[-1]["i"]
 raise Hold("ambiguous or missing support reference")
def relation(r):
 s=r["text"]
 if re.search(r"\b(?:nad podlog|nad ziem|od podlog|od ziem)",s):return "R"
 if re.search(r"\b(?:na podlodze|na ziemi|na posadzce|przy podlozu)\b",s):return "G"
 if re.search(r"\b(?:naroznik|rog)\w*",s) and re.search(r"\bpod\b",s):return "L"
 if re.search(r"\b(?:okreg|kolo)\w*",s):return "C"
 if re.search(r"\b(?:rzed|szereg)\w*",s):return "W"
 if re.search(r"\b(?:na obu|na dwoch)\b",s):return "B"
 if re.search(r"\b(?:po lewej i prawej|z przodu i z tylu)\b",s):return "P"
 if re.search(r"\bna\b",s):return "T"
 raise Hold("unknown support relation")
def count(r):
 words=[n for w,n in COUNT.items() if re.search(r"\b"+w+r"\b",r["text"])]
 return words[0] if len(words)==1 else 1
def field(r,pattern):
 m=re.search(pattern,r["text"])
 if not m:raise Hold("source relation parameter absent")
 return get_number(m[1])
def axis(r):
 if re.search(r"\b(?:wzdluz glebokosci|osi y|z przodu i z tylu)\b",r["text"]):return "y"
 if re.search(r"\b(?:wzdluz szerokosci|osi x|po lewej i prawej)\b",r["text"]):return "x"
 raise Hold("axis not explicit")
def validate(plan,raw):
 need(len(raw)<=1500,"plan too long")
 lines=raw.strip().splitlines();need(lines and lines[0] in ("A","C"),"no admissible typed plan")
 need((lines[0]=="C")==plan["csg"],"tool does not match local source goal")
 need(len(lines)-1==len(plan["rows"]),"omitted or extra source clauses")
 output=[]
 for r,line in zip(plan["rows"],lines[1:]):
  t=line.split();prior=plan["rows"][:r["i"]-1]
  need(t and t[0]==str(r["i"]),"wrong clause order")
  if lines[0]=="C":
   need(len(t)==8 and t[1] in ("ADD","CUT") and all(x.isdecimal() for x in t[2:]),"invalid solid operation")
   ids=list(map(int,t[2:5]));posids=list(map(int,t[5:8]));size=verify_dimensions(r,ids)
   cut=bool(re.search(r"\b(?:wytnij|wyciecie|odejmij|wydraz|wybierz|wneke|otwor)\b",r["text"]))
   need((t[1]=="CUT")==cut,"operation differs from source")
   if r["i"]==1:need(posids==[0,0,0] and t[1]=="ADD","root must be at origin");pos=[0]*3
   else:
    need(all(i>0 for i in posids),"position missing")
    m=re.search(r"(?:od|punktu|naroznik)\s+(?:punktu )?(-?\d+(?:[.,]\d+)?)\s*/\s*(-?\d+(?:[.,]\d+)?)\s*/\s*(-?\d+(?:[.,]\d+)?)\s*cm",r["text"])
    need(m is not None,"source position must be explicit X/Y/Z")
    pos=[source_number(r["tokens"],i) for i in posids];need(pos==[get_number(x) for x in m.groups()],"source position differs")
   need(set(ids+([i for i in posids if i]))==set(range(1,len(r["tokens"])+1)),"unused numeric evidence")
   output.append(("cut" if cut else "add",tuple(round(x*100) for x in pos),tuple(round(x*100) for x in size)));continue
  need(len(t)>=5 and all(x.isdecimal() for x in t[1:4]),"invalid assembly operation")
  ids=list(map(int,t[1:4]));dims=verify_dimensions(r,ids);kind=t[4];args=t[5:];used=set(ids)
  need(kind==relation(r),"support relation differs from source")
  f=lambda x:f"{x:g}"
  def get(i):
   need(i.isdecimal(),"non-numeric index");i=int(i);used.add(i);return source_number(r["tokens"],i)
  def parent(i):
   need(i.isdecimal() and int(i)==reference(r,prior),"parent differs from source")
   return prior[int(i)-1]["label"]
  c=count(r);need(c>=1,"bad count")
  if kind=="G":need(not args and r["i"]==1 and c==1,"ground operation");name="ground";outargs=()
  elif kind=="R":
   need(len(args)==1 and r["i"]==1 and c==1,"raised operation")
   value=get(args[0]);need(value==field(r,r"(\d+(?:[.,]\d+)?) cm (?:nad podlog|nad ziem|od ziem|od podlog)"),"height differs from source")
   name="raised";outargs=(f(value),)
  elif kind in ("T","B"):
   need(len(args)==1 and c==1,"single top/bridge operation");name={"T":"top","B":"bridge"}[kind];outargs=(parent(args[0]),)
  elif kind in ("L","P"):
   need(len(args)==(2 if kind=="L" else 3) and c==(4 if kind=="L" else 2),"support count")
   target=parent(args[0]);value=get(args[-1])
   need(value==field(r,r"(\d+(?:[.,]\d+)?) cm od krawedz"),"edge inset differs from source")
   # Count words add numeric evidence, but count is implicit in these registry operations.
   cs=[i for i,v in enumerate(r["tokens"],1) if i not in used and v==c];need(len(cs)==1,"implicit count unsupported");used.add(cs[0])
   if kind=="L":name="legs";outargs=(target,f(value))
   else:need(args[1]==axis(r),"pair axis differs");name="pair";outargs=(target,args[1],f(value))
  elif kind in ("W","C"):
   need(len(args)==(4 if kind=="W" else 3),"group arguments")
   nc=get(args[0]);need(nc==c and nc>=2 and nc<=8,"group count differs from source")
   target=parent(args[1]);value=get(args[-1])
   if kind=="W":
    need(args[2]==axis(r),"row axis differs from source");need(value==field(r,r"(?:co|odstep(?: srodkow)?|odleglosc(?: srodkow)?)\s*(\d+(?:[.,]\d+)?) cm"),"spacing differs")
    name="row";outargs=(f(nc),target,args[2],f(value))
   else:
    need(value==field(r,r"promien\w*\s*(\d+(?:[.,]\d+)?) cm"),"radius differs")
    name="ring";outargs=(f(nc),target,f(value))
  else:raise Hold("unsupported relation")
  need(used==set(range(1,len(r["tokens"])+1)),"unused numeric evidence")
  output.append((r["color"],r["shape"],r["label"],*[f(x) for x in dims],name,outargs,r["surface"]))
 return lines[0],output
def verification(mode,archive,recipe=None):
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  need(z.testzip() is None,"archive corrupt")
  raw=z.read("model.glb");preview=z.read("preview.png");report=json.loads(z.read("report.json"))
  need(decode(preview)[0]>0,"preview invalid")
 d,b=parse(raw);m={};tris=[];inspect(lambda i,n:raw[i:i+n],len(raw),triangles=tris,metrics=m)
 need(m["triangles"]==report["triangles"] and 4<=len(tris)<=20000,"actual GLB geometry invalid")
 evidence={"artifact_sha256":hashlib.sha256(archive).hexdigest(),"glb_sha256":hashlib.sha256(raw).hexdigest(),"triangles":len(tris),"asset_dims_m":m["dims"],"local":True,"network":"none","preview":"geometry-only"}
 if mode=="A":
  from sketch_glb060 import texture
  parts={p["name"]:p for p in recipe["parts"]};mats={p["id"]:p for p in recipe["materials"]}
  need(len(d["nodes"])==len(parts),"missing model parts")
  for node in d["nodes"]:
   p=parts[node["name"]];prim=d["meshes"][node["mesh"]]["primitives"][0];a=d["accessors"][prim["attributes"]["POSITION"]]
   expected=[p["position"][0],p["position"][2],-p["position"][1]];size=[p["size"][0],p["size"][2],p["size"][1]]
   # Decode positions from actual GLB bytes, rather than trusting accessor bounds.
   v=d["bufferViews"][a["bufferView"]];start=v.get("byteOffset",0)+a.get("byteOffset",0)
   pts=[struct.unpack_from("<3f",b,start+i*v["byteStride"]) for i in range(a["count"])]
   for i in range(3):
    low=min(row[i] for row in pts);high=max(row[i] for row in pts)
    need(abs((high+low)/2-expected[i])<1e-5 and abs(high-low-size[i])<1e-5,"actual part bounds differ")
   mat=mats[p["material"]];pbr=d["materials"][prim["material"]]["pbrMetallicRoughness"]
   need(abs(pbr["metallicFactor"]-mat["metallic"])<1e-7 and abs(pbr["roughnessFactor"]-mat["roughness"])<1e-7,"actual material factors differ")
   expected_color=[*mat["color"],1] if mat["texture"]=="solid" else [1,1,1,1]
   need(all(abs(a-b)<1e-7 for a,b in zip(pbr["baseColorFactor"],expected_color)),"actual material colour differs")
   if mat["texture"]!="solid":
    im=d["images"][d["textures"][pbr["baseColorTexture"]["index"]]["source"]];v=d["bufferViews"][im["bufferView"]];start=v.get("byteOffset",0)
    need(b[start:start+v["byteLength"]]==texture(mat),"actual procedural texture differs")
  evidence["parts"]=len(parts);evidence["materials"]=len(mats)
 else:
  v=0.;edges=collections.Counter()
  for a,c,e in tris:
   v+=(a[0]*(c[1]*e[2]-c[2]*e[1])+a[1]*(c[2]*e[0]-c[0]*e[2])+a[2]*(c[0]*e[1]-c[1]*e[0]))/6
   for x,y in ((a,c),(c,e),(e,a)):edges[tuple(sorted((tuple(x),tuple(y))))]+=1
  need(abs(v-report["volume_m3"])<1e-7 and all(n==2 for n in edges.values()),"actual solid topology differs")
  evidence["volume_m3"]=v;evidence["watertight_edges"]=True
 return evidence
import goal_contract068 as contract
