"""Non-destructive tuning of a unique named GLB material's PBR factors."""
import base64,copy,hashlib,io,json,math,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from glb_scene060 import inspect
from glb_preview060 import raster
from glb_pbr_bind065 import unique,visible_meshes
from program_adapters import safe_path
BAD="Nie zmieniłem parametrów materiału GLB. Wymagam statycznego samodzielnego GLB 2.0 do 6 MiB, jednej używanej nazwy materiału OPAQUE i wartości 0–100%. Oryginał bez zmian."
RE=re.compile(r"(?iu)(?:ustaw|zmień|zmien)\s+(?:parametry\s+)?materia[łl]u?\s+([A-Za-z0-9_-]{1,80})\s+w\s+(?:modelu\s+)?GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s*:?\s*(?:chropowatość|chropowatosc)\s+([0-9]{1,3})\s*%\s+(?:i\s+)?(?:metaliczność|metalicznosc)\s+([0-9]{1,3})\s*%[?!]?")
def request(text):
 m=RE.fullmatch(text.strip())
 return (m[2],m[1],int(m[3]),int(m[4])) if m else None
def sha(data):return hashlib.sha256(data).hexdigest()
def factor(row,k):
 x=row.get(k,1)
 if type(x) not in (int,float) or not math.isfinite(x) or not 0<=x<=1:raise ValueError(BAD)
 return x
def build(raw,name,rough,metal):
 if not (0<=rough<=100 and 0<=metal<=100):raise ValueError(BAD)
 doc,chunk=parse(raw);n=struct.unpack_from("<I",raw,12)[0]
 if n>80000 or len(chunk)<8 or struct.unpack_from("<I4s",chunk)!=(len(chunk)-8,b"BIN\0"):raise ValueError(BAD)
 json.loads(raw[20:20+n],object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError(BAD)))
 matches=[i for i,m in enumerate(doc.get("materials",[])) if m.get("name")==name]
 if len(matches)!=1:raise ValueError(BAD)
 i=matches[0];mat=doc["materials"][i]
 if mat.get("alphaMode","OPAQUE")!="OPAQUE":raise ValueError(BAD)
 visible=visible_meshes(doc)
 count=sum(p.get("material")==i for j,m in enumerate(doc["meshes"]) if j in visible for p in m["primitives"])
 if not count:raise ValueError(BAD)
 old=copy.deepcopy(doc)
 pbr=mat.setdefault("pbrMetallicRoughness",{})
 before=[factor(pbr,k) for k in ("roughnessFactor","metallicFactor")]
 pbr["roughnessFactor"],pbr["metallicFactor"]=rough/100,metal/100
 if before==[rough/100,metal/100]:raise ValueError(BAD)
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4)
 out=struct.pack("<4sIII4s",b"glTF",2,20+len(js)+len(chunk),len(js),b"JSON")+js+chunk
 if len(out)>CAP:raise ValueError(BAD)
 mt={};tri=[];mt2={};tri2=[]
 inspect(lambda i,n:raw[i:i+n],len(raw),triangles=tri,metrics=mt)
 inspect(lambda i,n:out[i:i+n],len(out),triangles=tri2,metrics=mt2)
 if tri!=tri2 or mt["dims"]!=mt2["dims"] or parse(out)[1]!=chunk:raise ValueError(BAD)
 # Only the selected factor fields may differ.
 expected=copy.deepcopy(old);expected["materials"][i].setdefault("pbrMetallicRoughness",{}).update(roughnessFactor=rough/100,metallicFactor=metal/100)
 if doc!=expected:raise ValueError(BAD)
 png=raster(tri,"iso")
 r={"source_sha256":sha(raw),"output_sha256":sha(out),"bin_sha256":sha(chunk[8:]),"material":name,"visible_primitives":count,"triangles":len(tri),"before_factors":before,"after_factors":[rough/100,metal/100],"orm_preserved":"metallicRoughnessTexture" in pbr,"geometry_unchanged":True,"preview":"geometry_only"}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",out);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
 return b.getvalue(),png,r
def answer(r):
 return f"Zmieniłem parametry PBR materiału {r['material']}: chropowatość {r['before_factors'][0]*100:g}% → {r['after_factors'][0]*100:g}%, metaliczność {r['before_factors'][1]*100:g}% → {r['after_factors'][1]*100:g}%. Geometria, UV i mapy zachowane. Wartości są mnożnikami map PBR, jeśli istnieją; nie zmieniają samych pikseli. Podgląd tylko geometrii. Oryginał bez zmian."
def handle(chat,cmd):
 try:
  path=safe_path(chat.s.w.root,cmd[0],{".glb"})
  with path.open("rb") as f:raw=f.read(CAP+1)
  a,png,r=build(raw,*cmd[1:]);return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(a).decode())
 except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
