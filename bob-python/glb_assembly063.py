"""Combine two self-contained static GLB scenes, preserving their binary assets."""
import base64,io,json,math,re,struct,zipfile
from glb_fit062 import parse,CAP
from glb_scene060 import inspect
from glb_preview060 import raster
from glb_bounds059 import integer
from program_adapters import safe_path
BAD="Nie połączyłem modeli. Potrzebuję dwóch różnych statycznych GLB 2.0 z osadzonymi materiałami, bez animacji, rozszerzeń i danych zewnętrznych. Limit wyniku 6 MiB, 20 tys. trójkątów."
KEYS=("bufferViews","accessors","meshes","nodes","materials","textures","images","samplers")
def request(text):
 # Explicit XYZ order, centimeters, no guessing units or axes.
 m=re.fullmatch(r"(?iu)(?:połącz|polacz|złóż|zloz)\s+modele\s+GLB\s+([A-Za-z0-9_./-]{1,140}\.glb)\s+i\s+([A-Za-z0-9_./-]{1,140}\.glb)\s*,?\s+drugi\s+(?:przesuń|przesun)\s+(-?[0-9]{1,5})/(-?[0-9]{1,5})/(-?[0-9]{1,5})\s*cm[?!]?",text.strip())
 return (m[1],m[2],tuple(int(m[i])/100 for i in (3,4,5))) if m else None
def append(raw,shift,out,binary):
 d,ch=parse(raw)
 if set(d)-set(KEYS)-{"asset","scene","scenes","buffers","extras"}:raise ValueError(BAD)
 if len(ch)<8 or ch[4:8]!=b"BIN\0" or struct.unpack_from("<I",ch)[0]!=len(ch)-8:raise ValueError(BAD)
 m={};inspect(lambda i,n:raw[i:i+n],len(raw),metrics=m)
 arrays={k:d.get(k,[]) for k in KEYS}
 if any(not isinstance(a,list) or len(a)>2000 or any(not isinstance(v,dict) for v in a) for a in arrays.values()):raise ValueError(BAD)
 offsets={k:len(out[k]) for k in KEYS};base=len(binary)
 def ref(v,k):
  i=integer(v)
  if i>=len(arrays[k]):raise ValueError(BAD)
  return i+offsets[k]
 def remap(obj,field,k):
  if field in obj:obj[field]=ref(obj[field],k)
 for v in arrays["bufferViews"]:
  if integer(v["buffer"])!=0:raise ValueError(BAD)
  i=integer(v.get("byteOffset",0));n=integer(v["byteLength"])
  if i+n>integer(d["buffers"][0]["byteLength"]):raise ValueError(BAD)
  v["byteOffset"]=i+base
 for v in arrays["accessors"]:
  if "sparse" in v or "bufferView" not in v:raise ValueError(BAD)
  remap(v,"bufferView","bufferViews")
 for v in arrays["meshes"]:
  for p in v["primitives"]:
   remap(p,"indices","accessors");remap(p,"material","materials")
   for k in p["attributes"]:p["attributes"][k]=ref(p["attributes"][k],"accessors")
 for v in arrays["nodes"]:
  remap(v,"mesh","meshes")
  if "children" in v:v["children"]=[ref(i,"nodes") for i in v["children"]]
 for v in arrays["images"]:
  if "bufferView" not in v or v.get("mimeType") not in ("image/png","image/jpeg"):raise ValueError(BAD)
  remap(v,"bufferView","bufferViews")
 for v in arrays["textures"]:
  if "source" not in v:raise ValueError(BAD)
  remap(v,"source","images");remap(v,"sampler","samplers")
 for v in arrays["materials"]:
  for obj,keys in ((v,("normalTexture","occlusionTexture","emissiveTexture")),(v.get("pbrMetallicRoughness",{}),("baseColorTexture","metallicRoughnessTexture"))):
   for k in keys:
    if k in obj:obj[k]["index"]=ref(obj[k]["index"],"textures")
 roots=[ref(i,"nodes") for i in d["scenes"][0]["nodes"]]
 for k,a in arrays.items():out[k].extend(a)
 out["scenes"][0]["nodes"].append(len(out["nodes"]))
 out["nodes"].append({"name":"Bob assembly part","children":roots,"translation":list(shift)})
 binary.extend(ch[8:])
 return m
def build(a,b,shift):
 if len(a)+len(b)>CAP or any(abs(v)>100 for v in shift):raise ValueError(BAD)
 doc={"asset":{"version":"2.0","generator":"Bob GLB assembly"},"scene":0,"scenes":[{"nodes":[]}],**{k:[] for k in KEYS}};binary=bytearray()
 ma=append(a,(0,0,0),doc,binary);mb=append(b,shift,doc,binary)
 doc["buffers"]=[{"byteLength":len(binary)}];doc={k:v for k,v in doc.items() if not isinstance(v,list) or v}
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4)
 glb=struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(binary),len(js),b"JSON")+js+struct.pack("<I4s",len(binary),b"BIN\0")+binary
 if len(glb)>CAP:raise ValueError(BAD)
 m={};tri=[];inspect(lambda i,n:glb[i:i+n],len(glb),triangles=tri,metrics=m)
 if m["triangles"]!=ma["triangles"]+mb["triangles"] or m["triangles"]>20000:raise ValueError(BAD)
 for i in range(3):
  if not math.isclose(m["lo"][i],min(ma["lo"][i],mb["lo"][i]+shift[i]),abs_tol=1e-8) or not math.isclose(m["hi"][i],max(ma["hi"][i],mb["hi"][i]+shift[i]),abs_tol=1e-8):raise ValueError(BAD)
 png=raster(tri,"iso");r={"triangles":m["triangles"],"dimensions_m":m["dims"],"translation_second_m":shift,"bin_concatenated":True,"materials":len(doc.get("materials",[])),"images":len(doc.get("images",[]))}
 zbuf=io.BytesIO()
 with zipfile.ZipFile(zbuf,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
 return zbuf.getvalue(),png,r
def answer(r):return f"Połączyłem dwa modele GLB: {r['triangles']} trójkątów, {r['materials']} materiałów, {r['images']} osadzonych obrazów. Druga część przesunięta o podane XYZ. Zachowałem dane binarne i materiały; to złożenie, nie spawanie siatek. Podgląd bez tekstur; oryginały bez zmian. Pobierz ZIP."
def handle(chat,cmd):
 a,b,shift=cmd
 try:
  p,q=[safe_path(chat.s.w.root,x,{".glb"}) for x in (a,b)]
  if p==q:raise ValueError(BAD)
  with p.open("rb") as f:x=f.read(CAP+1)
  with q.open("rb") as f:y=f.read(CAP+1)
  raw,png,r=build(x,y,shift)
  from assembly_revision063 import anchor
  return chat.result(answer(r),anchor=anchor(chat.project_key(),(a,b),(x,y),shift),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(raw).decode())
 except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,UnicodeError,struct.error,RecursionError):return chat.result(BAD)
