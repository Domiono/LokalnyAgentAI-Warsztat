"""Lossless sharing of byte-identical embedded image payloads; every image alias kept."""
import base64,copy,hashlib,io,json,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from scene_render066 import scene
from glb_texture_reduce065 import pack_raw,unique
from glb_bounds059 import integer
from glb_scene060 import inspect
from glb_preview060 import raster
from program_adapters import safe_path
BAD="Nie przygotowałem kopii GLB. Wymagam statycznego samodzielnego GLB do 6 MiB, rozłącznych zakresów BIN, poprawnych osadzonych PNG/JPEG i bez dodatkowych rozszerzeń. Oryginał bez zmian."
SAME="Nie znalazłem oddzielnie zapisanych identycznych map obrazu dających oszczędność rozmiaru. Nie utworzyłem kopii."
P=re.compile(r"(?iu)(?:połącz|polacz|usuń|usun|zoptymalizuj)\s+(?:bezstratnie\s+)?(?:powtarzające się|powtarzajace sie|identyczne|zduplikowane|podwójne|podwojne)\s+(?:osadzone\s+)?(?:tekstury|mapy)(?:\s+obrazu)?\s+w\s+modelu\s+(?:GLB\s+)?([A-Za-z0-9_./-]{1,160}\.glb)[?!]?")
def request(t):
 m=P.fullmatch(t.strip());return m[1] if m else None
def need(b):
 if not b:raise ValueError(BAD)
def sha(b):return hashlib.sha256(b).hexdigest()
def optimize(raw):
 doc,bc=parse(raw);n=struct.unpack_from("<I",raw,12)[0];need(n<=80000)
 json.loads(raw[20:20+n],object_pairs_hook=unique)
 need(len(bc)>=8 and struct.unpack_from("<I4s",bc)==(len(bc)-8,b"BIN\0"))
 oldbin=bc[8:];original=copy.deepcopy(doc);before,m,imgs=scene(raw)
 views=doc["bufferViews"];images=doc["images"];access=doc["accessors"];bs=integer(doc["buffers"][0]["byteLength"]);need(len(doc["buffers"])==1 and 0<=len(oldbin)-bs<=3 and 1<=len(views)<=3000)
 spans=[]
 for v in views:
  s=integer(v.get("byteOffset",0));size=integer(v["byteLength"]);need(integer(v["buffer"])==0 and size>0 and s+size<=bs);spans.append((s,s+size))
 ordered=sorted(spans);need(all(a[1]<=b[0] for a,b in zip(ordered,ordered[1:])))
 accessviews=set()
 for a in access:
  need("sparse" not in a)
  if "bufferView" in a:accessviews.add(integer(a["bufferView"]))
 # Deduplicate only image-only BufferViews with no metadata or data interpretation.
 rep={};seen={};duplicates={}
 for im in images:
  v=integer(im["bufferView"]);need(v<len(views) and v not in accessviews and not(set(views[v])-{"buffer","byteOffset","byteLength"}))
  s,e=spans[v];blob=oldbin[s:e];key=(im["mimeType"],sha(blob),len(blob))
  if v in rep:continue
  if key in seen:
   first=seen[key];a,b=spans[first];need(oldbin[a:b]==blob);rep[v]=first;duplicates[v]=first
  else:seen[key]=v;rep[v]=v
 if not duplicates:raise ValueError(SAME)
 data=bytearray();newviews=[];remap={}
 for i,(s,e) in enumerate(spans):
  if i in duplicates:continue
  data.extend(b"\0"*((-len(data))%4));v=copy.deepcopy(views[i]);v["byteOffset"]=len(data);remap[i]=len(newviews);newviews.append(v);data.extend(oldbin[s:e])
 for old,first in duplicates.items():remap[old]=remap[first]
 data.extend(b"\0"*((-len(data))%4));doc["buffers"][0]["byteLength"]=len(data);doc["bufferViews"]=newviews
 for a in access:
  if "bufferView" in a:a["bufferView"]=remap[a["bufferView"]]
 for im in images:im["bufferView"]=remap[im["bufferView"]]
 out=pack_raw(doc,data)
 if len(out)>=len(raw):raise ValueError(SAME)
 verified,vc=parse(out);nb=vc[8:];after,m2,imgs2=scene(out);need(before==after and all(m[k]==m2[k] for k in m if k!="bytes") and imgs==imgs2)
 for k in ("nodes","scenes","meshes","materials","textures","samplers"):need(original.get(k)==verified.get(k))
 # Check every original view's exact byte content including all geometry/UV
 # and every original image/alias and accessor's metadata after remap.
 for i,(s,e) in enumerate(spans):
  v=verified["bufferViews"][remap[i]];need(oldbin[s:e]==nb[v["byteOffset"]:v["byteOffset"]+v["byteLength"]])
 for field in ("images","accessors"):
  for a,b in zip(original[field],verified[field]):
   expected=copy.deepcopy(a)
   if "bufferView" in expected:expected["bufferView"]=remap[expected["bufferView"]]
   need(expected==b)
 report={"file_before":len(raw),"file_after":len(out),"saved_bytes":len(raw)-len(out),"shared_payloads":len(duplicates),"image_aliases":len(images),"source_sha256":sha(raw),"output_sha256":sha(out),"triangles":m["triangles"],"dimensions_m":m["dims"],"all_image_and_accessor_bytes_identical":True}
 png=raster(after,"iso");return out,png,report
def answer(r):return f"Połączyłem {r['shared_payloads']} powtarzanych zapisów obrazów bezstratnie. GLB {r['file_before']} → {r['file_after']} B, zaoszczędzone {r['saved_bytes']} B. Zachowane wszystkie {r['image_aliases']} obrazy i ich nazwy, materiały, UV oraz {r['triangles']} trójkątów. Podgląd geometrii; rozmiar pliku, nie pomiar RAM, VRAM ani FPS. Oryginał bez zmian."
def handle(chat,path):
 try:
  p=safe_path(chat.s.w.root,path,{".glb"})
  with p.open("rb") as f:raw=f.read(CAP+1)
  out,png,r=optimize(raw);b=io.BytesIO()
  with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
   z.writestr("model.glb",out);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
  return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(b.getvalue()).decode())
 except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError) as e:return chat.result(SAME if str(e)==SAME else BAD)
