"""Static GLB resource reachability from every node, preserving all node names/hierarchy."""
import base64,copy,hashlib,io,json,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from glb_texture_reduce065 import pack_raw,unique
from glb_bounds059 import integer
from scene_render066 import scene
from glb_preview060 import raster
from program_adapters import safe_path
BAD="Nie przygotowałem kopii GLB. Wymagam statycznego samodzielnego GLB do 6 MiB bez animacji, rozszerzeń, nieznanych pól/metadanych, z poprawnymi zakresami i mapami. Nie usuwam węzłów ani używanych zasobów. Oryginał bez zmian."
SAME="Nie znalazłem nieużywanych zasobów dających oszczędność rozmiaru. Nie utworzyłem kopii."
P=re.compile(r"(?iu)(?:usuń|usun|wyczyść|wyczysc|zoptymalizuj)\s+(?:bezstratnie\s+)?(?:nieużywane|nieuzywane|zbędne|zbedne)\s+zasoby\s+w\s+modelu\s+(?:GLB\s+)?([A-Za-z0-9_./-]{1,160}\.glb)[?!]?")
def request(t):
 m=P.fullmatch(t.strip());return m[1] if m else None
KINDS=("meshes","materials","textures","samplers","images","accessors","bufferViews")
FIELDS={
 "doc":"asset scene scenes nodes meshes materials textures samplers images accessors bufferViews buffers extras",
 "asset":"version minVersion generator copyright",
 "scene":"name nodes","node":"name children mesh matrix translation rotation scale",
 "meshes":"name primitives","primitive":"attributes indices material mode",
 "materials":"name pbrMetallicRoughness normalTexture occlusionTexture emissiveTexture emissiveFactor alphaMode alphaCutoff doubleSided",
 "pbr":"baseColorFactor metallicFactor roughnessFactor baseColorTexture metallicRoughnessTexture",
 "info":"index texCoord scale strength","textures":"name source sampler","samplers":"name magFilter minFilter wrapS wrapT",
 "images":"name mimeType bufferView","accessors":"name bufferView byteOffset componentType normalized count type min max",
 "bufferViews":"name buffer byteOffset byteLength byteStride target","buffer":"name byteLength",
}
def need(b):
 if not b:raise ValueError(BAD)
def sha(b):return hashlib.sha256(b).hexdigest()
def keys(o,k):need(isinstance(o,dict) and set(o)<=set(FIELDS[k].split()))
def rows(d,k):
 a=d.get(k,[]);need(isinstance(a,list) and len(a)<=3000);return a
def extra(d):
 # Only the existing Bob PBR provenance: it records a stable node index/name,
 # not indexes of arrays we compact. Keep it byte-for-byte semantically.
 if "extras" not in d:return
 ex=d["extras"];need(isinstance(ex,dict) and set(ex)=={"bob_world_pbr068"})
 r=ex["bob_world_pbr068"];need(isinstance(r,dict) and set(r)==set("source_sha256 source_bin_sha256 node node_index primitive_material texture_period_m verified_m_per_uv uv_multiplier uv_count map_sha256 original_geometry_unchanged model_invoked".split()))
 need(type(r["node_index"]) is int and 0<=r["node_index"]<len(d["nodes"]) and d["nodes"][r["node_index"]].get("name")==r["node"])
def refs(kind,row):
 """Generate (owner, key, target-array) reference triples only."""
 keys(row,kind)
 if kind=="meshes":
  for p in row["primitives"]:
   keys(p,"primitive");need(isinstance(p["attributes"],dict) and p.get("mode",4)==4)
   for k in p["attributes"]:
    need(bool(re.fullmatch(r"(?:POSITION|NORMAL|TANGENT|TEXCOORD_[0-9]+|COLOR_[0-9]+)",k)))
    yield p["attributes"],k,"accessors"
   if "indices" in p:yield p,"indices","accessors"
   if "material" in p:yield p,"material","materials"
 elif kind=="materials":
  p=row.get("pbrMetallicRoughness",{});keys(p,"pbr")
  for parent,k in ((p,"baseColorTexture"),(p,"metallicRoughnessTexture"),(row,"normalTexture"),(row,"occlusionTexture"),(row,"emissiveTexture")):
   if k in parent:
    info=parent[k];keys(info,"info");yield info,"index","textures"
 elif kind=="textures":
  yield row,"source","images"
  if "sampler" in row:yield row,"sampler","samplers"
 elif kind=="images":yield row,"bufferView","bufferViews"
 elif kind=="accessors":yield row,"bufferView","bufferViews"
def graph(doc):
 keys(doc,"doc");keys(doc["asset"],"asset");extra(doc);buffers=rows(doc,"buffers");need(len(buffers)==1);keys(buffers[0],"buffer")
 for s in rows(doc,"scenes"):keys(s,"scene")
 arrays={k:rows(doc,k) for k in KINDS};used={k:set() for k in KINDS}
 def visit(kind,i):
  i=integer(i);need(i<len(arrays[kind]))
  if i in used[kind]:return
  used[kind].add(i)
  for o,k,target in refs(kind,arrays[kind][i]):visit(target,o[k])
 for n in rows(doc,"nodes"):
  keys(n,"node")
  if "mesh" in n:visit("meshes",n["mesh"])
  for i in n.get("children",[]):need(integer(i)<len(doc["nodes"]))
 # Even unreachable rows must be standard and well-defined (no unknown semantics).
 for kind,a in arrays.items():
  for row in a:
   for o,k,target in refs(kind,row):need(integer(o[k])<len(arrays[target]))
 return arrays,used
def optimize(raw):
 doc,bc=parse(raw);n=struct.unpack_from("<I",raw,12)[0];need(n<=80000)
 json.loads(raw[20:20+n],object_pairs_hook=unique)
 need(len(bc)>=8 and struct.unpack_from("<I4s",bc)==(len(bc)-8,b"BIN\0"))
 data0=bc[8:];bs=integer(doc["buffers"][0]["byteLength"]);need(0<=len(data0)-bs<=3)
 original=copy.deepcopy(doc);arrays,used=graph(doc);before,m,_=scene(raw)
 spans=[]
 for v in arrays["bufferViews"]:
  s=integer(v.get("byteOffset",0));n=integer(v["byteLength"]);need(v["buffer"]==0 and n>0 and s+n<=bs);spans.append((s,s+n))
 ordered=sorted(spans);need(all(a[1]<=b[0] for a,b in zip(ordered,ordered[1:])))
 remap={k:{i:j for j,i in enumerate(sorted(used[k]))} for k in KINDS};counts={k:len(arrays[k])-len(used[k]) for k in KINDS}
 if not any(counts.values()):raise ValueError(SAME)
 compact=bytearray()
 for kind in KINDS:
  if kind not in doc:continue
  new=[]
  for i in sorted(used[kind]):
   row=copy.deepcopy(arrays[kind][i])
   for o,k,target in refs(kind,row):o[k]=remap[target][o[k]]
   if kind=="bufferViews":
    compact.extend(b"\0"*((-len(compact))%4));row["byteOffset"]=len(compact);a,b=spans[i];compact.extend(data0[a:b])
   new.append(row)
  if new:doc[kind]=new
  else:doc.pop(kind)
 for n in doc["nodes"]:
  if "mesh" in n:n["mesh"]=remap["meshes"][n["mesh"]]
 compact.extend(b"\0"*((-len(compact))%4));doc["buffers"][0]["byteLength"]=len(compact);out=pack_raw(doc,compact)
 if len(out)>=len(raw):raise ValueError(SAME)
 final,chunk=parse(out);newdata=chunk[8:];arrays2,used2=graph(final);need(all(len(arrays2[k])==len(used2[k])==len(used[k]) for k in KINDS))
 after,m2,_=scene(out);need(before==after and all(m[k]==m2[k] for k in m if k!="bytes"))
 # Invert every remapped reference and compare complete retained metadata.
 inverse={k:{j:i for i,j in remap[k].items()} for k in KINDS}
 for kind in KINDS:
  for i,j in remap[kind].items():
   row=copy.deepcopy(arrays2[kind][j]);old=arrays[kind][i]
   for o,k,target in refs(kind,row):o[k]=inverse[target][o[k]]
   if kind=="bufferViews":
    s=row.get("byteOffset",0);a,b=spans[i];need(newdata[s:s+row["byteLength"]]==data0[a:b]);row.pop("byteOffset",None)
    old=copy.deepcopy(old);old.pop("byteOffset",None)
   need(row==old)
 nodes=copy.deepcopy(final["nodes"])
 for n in nodes:
  if "mesh" in n:n["mesh"]=inverse["meshes"][n["mesh"]]
 need(nodes==original["nodes"])
 for k in ("asset","scene","scenes","extras"):need(original.get(k)==final.get(k))
 report={"file_before":len(raw),"file_after":len(out),"saved_bytes":len(raw)-len(out),"removed":counts,"nodes_preserved":len(nodes),"triangles":m["triangles"],"dimensions_m":m["dims"],"all_retained_resource_bytes_identical":True,"source_sha256":sha(raw),"output_sha256":sha(out)}
 return out,raster(after,"iso"),report
def answer(r):
 c=r["removed"];return f"Usunąłem tylko nieużywane zasoby z kopii GLB: siatki {c['meshes']}, materiały {c['materials']}, obrazy {c['images']}, bloki danych {c['bufferViews']}. Plik {r['file_before']} → {r['file_after']} B, zaoszczędzone {r['saved_bytes']} B. Zachowane wszystkie {r['nodes_preserved']} węzły (także niewidoczne), geometria {r['triangles']} trójkątów, UV i aktywne tekstury. Podgląd geometrii, nie pomiar FPS. Oryginał bez zmian."
def handle(chat,path):
 try:
  p=safe_path(chat.s.w.root,path,{".glb"})
  with p.open("rb") as f:raw=f.read(CAP+1)
  out,png,r=optimize(raw);b=io.BytesIO()
  with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
   z.writestr("model.glb",out);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
  return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(b.getvalue()).decode())
 except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError) as e:return chat.result(SAME if str(e)==SAME else BAD)
