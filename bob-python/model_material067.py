"""Natural whole-object/mixed material edits of validated local model geometry."""
import base64,copy,hashlib,io,json,re,zipfile
import template_preset as tp
from creative_intent import CREATE,explicit_creative
from creative_recipe import validate_recipe
from preset_local066 import pack,explicit_render
from local_blender059 import current,prepare,revision
from glb_fit062 import parse
from sketch_glb060 import texture
BAD="Nie zmieniłem materiału modelu. Wskaż jeden prosty obiekt i jeden materiał, np. „Zrób całe drewniane krzesło” albo „Zrób drewniany stół z metalowymi nogami”. Dla mieszanego modelu możesz wskazać nogi, stelaż, blat, siedzisko, oparcie lub uchwyty."
HOLD="Nie potwierdziłem aktualnego modelu do zmiany. Podaj jego nazwę lub ponownie pokaż model; nie zmieniam przypadkowego wcześniejszego szkicu."
MATS=[(re.compile(r"drewn(?:o|a|ian(?:y|a|e|ego|ej|ym|ymi|ych|u)?)"),"wood"),(re.compile(r"metal(?:u|ow(?:y|a|e|ego|ej|ym|ymi|ych|u)?)?"),"metal"),(re.compile(r"kamien(?:ia|n(?:y|a|e|ego|ej|ym|ymi|ych|u)?)?"),"stone"),(re.compile(r"tkanin(?:a|y|e|owa|owy|owe|owym|owymi)?"),"fabric")]
COLORS={"wood":[.31,.16,.07],"metal":[.37,.38,.39],"stone":[.45,.43,.4],"fabric":[.37,.38,.39]}
POLISH={"wood":"drewno","metal":"metal","stone":"kamień","fabric":"tkanina"}
ROLES={"nogami":"legs","stelazem":"frame","blatem":"top","siedziskiem":"seat","oparciem":"back","uchwytami":"handles"}
ROLE_LABEL={"legs":"nogi","frame":"stelaż","top":"blat","seat":"siedzisko","back":"oparcie","handles":"uchwyty"}
ALLOWED={"mi","model","modelu","3d","caly","cala","cale","calego","calej","calosci","w","z","kolor","kolorze","prosty","prosta","proste","je","go","ja","ten","ta","to","na"}
CHANGE=re.compile(r"^(?:(?:to|a|prosze|teraz)[, ]+)*(?:zmien|przerob)\b\s*")
KEEP_SIZE=re.compile(r"[, ]+bez\s+zmiany\s+wymiarow[.!?]*$")
def material(word):
 return next((v for p,v in MATS if p.fullmatch(word)),None)
def request(text):
 if not isinstance(text,str) or len(text)>350 or explicit_render(text):return None
 kind=explicit_creative(text)
 if kind not in (None,"model3d","diagnosis"):return None
 t=tp._normalized(text);m=CREATE.match(t);change=False
 if not m:
  m=CHANGE.match(t);change=True
 if not m:return None
 body=t[m.end():]
 if change:body=KEEP_SIZE.sub("",body)
 words=re.findall(r"\b\w+\b",body)
 if not any(material(w) for w in words):return None
 if not any(any(re.fullmatch(p,w) for p in tp.NOUN) or w in ("je","go","ja","model","modelu") for w in words):return None
 # A multi-sentence model specification belongs to composition, even if invalid.
 # Never consume its materials as one preset-wide edit.
 if not change:
  from natural_composition066 import request as composition_request
  if composition_request(text) is not None:return None
 size=tp._SIZE.search(body);suffix=""
 if size:
  if change or not tp._dimensions(size):return ()
  suffix=body[size.start():];body=body[:size.start()]
 body=re.sub(r"[,.?!]+"," ",body).strip()
 alt=None;role=None
 mix=re.search(r"\s+z\s+(\w+)\s+("+"|".join(ROLES)+r")$",body)
 if mix:
  alt=material(mix[1]);role=ROLES[mix[2]]
  if alt is None:return ()
  body=body[:mix.start()].strip()
 kinds=set();nouns=[];materials=set();colors=set();pronoun=False
 for word in body.split():
  known=word in ALLOWED or change and word in ("material","materialu")
  if word in ("je","go","ja"):pronoun=True
  for i,p in enumerate(tp.NOUN):
   if re.fullmatch(p,word):kinds.add(tp.KINDS[i]);nouns.append(word);known=True
  mat=material(word)
  if mat:materials.add(mat);known=True
  for i,p in enumerate(tp.COLORS):
   if re.fullmatch(p,word):colors.add(i);known=True
  if not known:return ()
 if not kinds and "model" in body.split() and any(x in body.split() for x in ("caly","cale","cala","calosci")):pronoun=True
 if change and not kinds and any(w in body.split() for w in ("material","model")):pronoun=True
 if len(materials)!=1 or len(kinds)>1 or len(colors)>1 or not kinds and not pronoun:return ()
 primary=next(iter(materials))
 if alt==primary:return ()
 return {"kind":next(iter(kinds)) if kinds else None,"noun":nouns[0] if nouns else None,"surface":primary,"alt":alt,"role":role,"color":list(tp.RGB[next(iter(colors))]) if colors else None,"size":suffix,"change":change}
def owns_failed_creation(text,cmd):
 """An invalid material parse owns only an actual supported-subject creation or an edit.
 Generic 'model 3D' plus a material is not evidence that the object is a supported preset.
 Treat all other explicit creation failures as unfulfilled, never auto-select a template.
 """
 if cmd!=() or explicit_creative(text)!="model3d":return True
 t=tp._normalized(text);created=CREATE.match(t)
 if not created:return True
 words=re.findall(r"\b\w+\b",t[created.end():])
 return any(any(re.fullmatch(p,w) for p in tp.NOUN) or w in ("je","go","ja") for w in words)

def role_match(kind,name,role):
 if role=="legs":return kind in ("chair","table","stool","bench") and (name.startswith(("leg_","center_leg_","front_leg_","rear_upright_")))
 if role=="frame":return kind in ("chair","table","stool","bench") and name.startswith(("leg_","center_leg_","front_leg_","rear_upright_","side_apron_","apron_","footrest_","support_","back_support_"))
 if role=="top":return kind in ("table","stool","cabinet") and name=="top"
 if role=="seat":return kind in ("chair","bench","stool") and (name.startswith("seat") or kind=="stool" and name=="top")
 if role=="back":return kind in ("chair","bench") and name.startswith(("backrest","back_board"))
 if role=="handles":return kind=="cabinet" and name.startswith(("handle_","standoff_"))
 return False
def new_material(surface,color):
 return {"id":"surface_"+surface,"texture":surface,"color":list(color),"roughness":.4 if surface=="metal" else .72,"metallic":.65 if surface=="metal" else 0.}
def convert(source,cmd):
 r=validate_recipe(source);old=copy.deepcopy(r);surface=cmd["surface"];alt=cmd["alt"];role=cmd["role"]
 color=cmd["color"] or next((m["color"] for m in r["materials"] if m["texture"]==surface),COLORS[surface])
 m=new_material(surface,color);r["materials"]=[m];selected=0
 if alt:r["materials"].append(new_material(alt,next((m["color"] for m in old["materials"] if m["texture"]==alt),COLORS[alt])))
 for p in r["parts"]:
  secondary=alt is not None and role_match(r["name"],p["name"],role);selected+=secondary
  p["material"]="surface_"+(alt if secondary else surface)
 if alt and (selected==0 or selected==len(r["parts"])):raise ValueError(BAD)
 r=validate_recipe(r)
 if [{k:v for k,v in p.items() if k!="material"} for p in old["parts"]]!=[{k:v for k,v in p.items() if k!="material"} for p in r["parts"]]:raise ValueError(BAD)
 return r,selected
def audit(archive,r):
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  glb=z.read("model.glb");doc,chunk=parse(glb);bin=chunk[8:];report=json.loads(z.read("report.json"));png=z.read("preview.png");recipe=z.read("recipe.json")
 mats={m["id"]:m for m in r["materials"]};expected={k:texture(m) for k,m in mats.items()};parts={p["name"]:p for p in r["parts"]};rows={}
 for node in doc["nodes"]:
  p=parts[node["name"]];prim=doc["meshes"][node["mesh"]]["primitives"][0];actual=doc["materials"][prim["material"]];m=mats[p["material"]];pbr=actual["pbrMetallicRoughness"]
  if actual["name"]!=m["id"] or pbr["metallicFactor"]!=m["metallic"] or pbr["roughnessFactor"]!=m["roughness"]:raise ValueError(BAD)
  image=doc["images"][doc["textures"][pbr["baseColorTexture"]["index"]]["source"]];view=doc["bufferViews"][image["bufferView"]];start=view["byteOffset"];blob=bin[start:start+view["byteLength"]]
  if blob!=expected[m["id"]]:raise ValueError(BAD)
  rows[node["name"]]={"surface":m["texture"],"texture_sha256":hashlib.sha256(blob).hexdigest(),"metallic":m["metallic"],"roughness":m["roughness"]}
 if set(rows)!=set(parts):raise ValueError(BAD)
 report["material_audit"]=rows;report["geometry_revision_only_material"]=True
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("recipe.json",recipe);z.writestr("report.json",json.dumps(report))
 return out.getvalue()
def handle(chat,text,cmd,a):
 chat.add("user",text)
 if not cmd:return chat.result(BAD)
 try:
  previous=None;draft=current(chat,a) if isinstance(a,dict) and a.get("kind")=="local_blender" else None
  if not cmd["size"] and draft and (cmd["kind"] is None or draft["recipe"]["name"]==cmd["kind"]):
   source=draft["recipe"];previous=revision(a)
   if not previous:return chat.result(HOLD)
  elif cmd["change"]:return chat.result(HOLD)
  elif cmd["noun"] is not None:
   source=tp.parse("zrob model 3d "+cmd["noun"]+cmd["size"])
   if source is None:return chat.result(BAD)
  else:return chat.result(HOLD)
  r,selected=convert(source,cmd);r,png,archive,report=pack(r);archive=audit(archive,r)
  anchor,_=prepare(chat,r)
  if previous and r!=source:anchor["previous_sketch"]=previous
  elif previous:
   for key in ("previous_sketch","next_sketch"):
    if re.fullmatch(r"[a-f0-9]{64}",str(a.get(key,""))):anchor[key]=a[key]
  if not current(chat,anchor):return chat.result(HOLD)
  desc=f"Materiał: {POLISH[cmd['surface']]} we wszystkich {report['parts']} częściach." if not cmd["alt"] else f"Materiał główny: {POLISH[cmd['surface']]}; {ROLE_LABEL[cmd['role']]} ({selected} części): {POLISH[cmd['alt']]}."
  if previous:desc+=" Zachowałem dokładne wymiary, kształty i położenie poprzedniego modelu."
  else:desc="Prosty model 3D "+tp.size_note("zrob model 3d "+cmd["noun"]+cmd["size"])+". "+desc
  return chat.result(desc+" Utworzyłem rzeczywisty GLB lokalnie, z osadzonymi proceduralnymi teksturami i sprawdzonym przypisaniem materiału do każdej części. Pobierz ZIP z modelem i edytowalną receptą. To szkic, nie fotorealistyczny render; nie potrzebujesz GitHuba ani folderu projektu.",anchor=anchor,recipe=r,tool="model3d",photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,zipfile.BadZipFile):return chat.result(BAD)

def recover_layout(source):
 """Recover a standard shape only if every non-material field and role matches."""
 try:
  r=validate_recipe(source);mats=r["materials"];parts=r["parts"]
  if r["name"] not in tp.KINDS or len(mats) not in (1,2):return None
  for m in mats:
   if m!=new_material(m["texture"],m["color"]):return None
  s=mats[0]["texture"];alt=mats[1]["texture"] if len(mats)==2 else None
  spec={"kind":r["name"],"surface":s,"primary_color":mats[0]["color"],"secondary_color":mats[1]["color"] if alt else [.18,.19,.20]}
  for i,key in enumerate(("width","depth","height")):
   spec[key]=round(max(p["position"][i]+p["size"][i]/2 for p in parts)-min(p["position"][i]-p["size"][i]/2 for p in parts),9)
  from creative_templates import expand
  plain=expand(spec)
  geometry=lambda x:[{k:v for k,v in p.items() if k!="material"} for p in x["parts"]]
  from sketch_edit059 import _same
  if not _same(geometry(plain),geometry(r)):return None
  if alt:
   selected={p["name"] for p in parts if p["material"]==mats[1]["id"]}
   role=next((v for v in ROLES.values() if {p["name"] for p in parts if role_match(r["name"],p["name"],v)}==selected),None)
   if not role:return None
  else:role=None
  return spec,alt,role,mats[1]["color"] if alt else None
 except (ValueError,TypeError,KeyError,IndexError,OverflowError):return None

def expand_spec(source,spec):
 from creative_templates import expand
 layout=recover_layout(source)
 r=expand(spec)
 if layout is None:return r
 _,alt,role,alt_color=layout;primary=spec["surface"]
 if alt==primary:alt=None
 r["materials"]=[new_material(primary,spec["primary_color"])]
 if alt:r["materials"].append(new_material(alt,alt_color))
 for p in r["parts"]:p["material"]="surface_"+(alt if alt and role_match(r["name"],p["name"],role) else primary)
 return validate_recipe(r)
