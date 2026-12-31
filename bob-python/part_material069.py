"""Non-destructive named part or expanded group material/color edit of current local geometry."""
import base64,copy,hashlib,io,json,re,zipfile
from natural_chat import fold
from creative_recipe import validate_recipe
from absolute_model064 import pack,linear
from local_blender059 import current,prepare,revision
from model_material067 import material as surface_for,COLORS as DEFAULT
from relational_model065 import COLORS
from sketch_glb060 import texture
from glb_fit062 import parse
from png_alpha056 import decode
BAD="Nie zmieniłem materiału wybranej części. Wskaż bieżący własny model z opisu, dokładną nazwę części lub grupy i jeden materiał albo kolor. Nie zmieniam reszty modelu ani nie wybieram przypadkowego wcześniejszego szkicu."
P=re.compile(r"(?:zmien|przerob|ustaw) (?:(material|kolor) (?:czesci|elementu|grupy)|tylko) ([a-z0-9_-]{1,32}) na ([a-z0-9#]+)(?:,? zachowaj reszte|,? bez zmiany reszty|,? bez zmiany wymiarow)?")
ALIASES={"nogi":"noga","polke":"polka","polki":"polka","blatu":"blat","platforme":"platforma","podstawe":"podstawa","podstawy":"podstawa","plyte":"plyta","deske":"deska","belke":"belka","bokow":"boki","wsporniki":"wspornik"}
def request(text):
 m=P.fullmatch(" ".join(fold(text).split()).rstrip(" .!?"))
 if not m:return None
 mode,name,word=m.groups();surface=surface_for(word);hexcol=COLORS.get(word)
 if re.fullmatch(r"#[a-f0-9]{6}",word):hexcol=word[1:]
 if mode=="kolor":surface=None
 elif mode=="material":hexcol=None
 if not surface and not hexcol:return ()
 return name,surface,hexcol
def need(b):
 if not b:raise ValueError(BAD)
def values(m):return {k:v for k,v in m.items() if k!="id"}
def select(parts,name):
 names=[p["name"] for p in parts]
 def find(q):
  direct=[n for n in names if n==q];prefix=[n for n in names if re.fullmatch(re.escape(q)+r"_[1-9][0-9]?",n)]
  need(not(direct and prefix))
  if prefix:
   ids=sorted(int(n.rsplit("_",1)[1]) for n in prefix);need(len(ids)>=2 and ids==list(range(1,len(ids)+1)))
  return direct or prefix
 selected=find(name)
 if not selected:selected=find(ALIASES.get(name,name))
 need(selected and len(selected)<len(parts));return set(selected)
def convert(source,cmd):
 r=validate_recipe(source);old=copy.deepcopy(r);name,surface,hexcol=cmd
 need(r["name"] in ("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic") and 2<=len(r["parts"])<=40)
 selected=select(r["parts"],name);materials={m["id"]:m for m in r["materials"]};changed=[]
 for p in r["parts"]:
  if p["name"] not in selected:continue
  oldmat=materials[p["material"]];new=copy.deepcopy(oldmat)
  if surface and surface!=oldmat["texture"]:new.update(texture=surface,color=DEFAULT[surface],metallic=.65 if surface=="metal" else 0.,roughness=.4 if surface=="metal" else .72)
  if hexcol:new["color"]=[linear(hexcol[i:i+2]) for i in (0,2,4)]
  if values(new)==values(oldmat):continue
  existing=next((m["id"] for m in materials.values() if values(m)==values(new)),None)
  if existing is None:
   i=1
   while ("local_edit_"+str(i)).casefold() in {k.casefold() for k in materials}:i+=1
   existing="local_edit_"+str(i);new["id"]=existing;materials[existing]=new
  p["material"]=existing;changed.append(p["name"])
 need(changed)
 used={p["material"] for p in r["parts"]};r["materials"]=[m for k,m in materials.items() if k in used];r=validate_recipe(r)
 previous={m["id"]:m for m in old["materials"]};now={m["id"]:m for m in r["materials"]}
 for a,b in zip(old["parts"],r["parts"]):
  need({k:v for k,v in a.items() if k!="material"}=={k:v for k,v in b.items() if k!="material"})
  if a["name"] not in selected:need(a==b and previous[a["material"]]==now[b["material"]])
 return r,sorted(selected),sorted(changed)
def signature(blob,r):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  need(z.testzip() is None);raw=z.read("model.glb");doc,chunk=parse(raw);b=chunk[8:];report=json.loads(z.read("report.json"));decode(z.read("preview.png"))
 parts={p["name"]:p for p in r["parts"]};mats={m["id"]:m for m in r["materials"]};out={}
 for node in doc["nodes"]:
  name=node["name"];p=parts[name];m=mats[p["material"]];prim=doc["meshes"][node["mesh"]]["primitives"][0];mat=doc["materials"][prim["material"]];pbr=mat["pbrMetallicRoughness"];attrs={}
  need(mat["name"]==m["id"] and abs(pbr["metallicFactor"]-m["metallic"])<1e-8 and abs(pbr["roughnessFactor"]-m["roughness"])<1e-8)
  for key,width in (("POSITION",12),("NORMAL",12),("TEXCOORD_0",8)):
   a=doc["accessors"][prim["attributes"][key]];v=doc["bufferViews"][a["bufferView"]];start=v.get("byteOffset",0)+a.get("byteOffset",0)
   attrs[key]=hashlib.sha256(b"".join(b[start+i*v["byteStride"]:start+i*v["byteStride"]+width] for i in range(a["count"]))).hexdigest()
  image=None
  if m["texture"]!="solid":
   im=doc["images"][doc["textures"][pbr["baseColorTexture"]["index"]]["source"]];v=doc["bufferViews"][im["bufferView"]];image=b[v["byteOffset"]:v["byteOffset"]+v["byteLength"]];need(image==texture(m) and pbr["baseColorFactor"]==[1,1,1,1])
  else:need("baseColorTexture" not in pbr and all(abs(v-e)<1e-7 for v,e in zip(pbr["baseColorFactor"],[*m["color"],1])))
  appearance=copy.deepcopy(pbr);appearance.pop("baseColorTexture",None)
  out[name]={"attrs":attrs,"pbr":appearance,"image":hashlib.sha256(image).hexdigest() if image else None,"surface":m["texture"]}
 need(set(out)==set(parts));return out,report
def handle(chat,text,cmd,a):
 chat.add("user",text)
 if not cmd:return chat.result(BAD)
 try:
  draft=current(chat,a) if isinstance(a,dict) and a.get("kind")=="local_blender" else None;need(draft is not None)
  prior=revision(a);need(prior is not None)
  old=draft["recipe"];r,selected,changed=convert(old,cmd);_,_,before,_=pack(old);r,png,archive,report=pack(r)
  a1,rep1=signature(before,old);a2,rep2=signature(archive,r);need(rep1["dimensions_m"]==rep2["dimensions_m"] and rep1["triangles"]==rep2["triangles"])
  for name,x in a1.items():
   y=a2[name];need(all(x["attrs"][k]==y["attrs"][k] for k in ("POSITION","NORMAL")))
   if name not in changed:need(x==y)
   elif x["surface"]==y["surface"]:need(x["attrs"]["TEXCOORD_0"]==y["attrs"]["TEXCOORD_0"])
  anchor,_=prepare(chat,r);anchor["previous_sketch"]=prior;need(current(chat,anchor) is not None)
  anchor["part_material069"]={"source_revision":prior,"selected":selected,"changed":changed,"artifact_sha256":hashlib.sha256(archive).hexdigest(),"model_invoked":False}
  return chat.result(f"Zmieniłem materiał lub kolor tylko wskazanych części: {', '.join(changed)}. Zachowałem dokładne pozycje, kształty i normalne wszystkich części oraz materiały, tekstury i UV pozostałych. Przy zmianie rodzaju materiału dopasowałem skalę jego proceduralnej tekstury. Rzeczywisty GLB i edytowalna recepta w ZIP. Oryginał bez zmian.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError,zipfile.BadZipFile):return chat.result(BAD)
