"""Lossless extraction of a named static subtree with exact ancestor transform chain."""
import base64,copy,hashlib,io,json,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from glb_prune068 import graph,refs,KINDS,pack_raw,unique
from glb_relative_place066 import ranges,local_delta
from glb_bounds059 import integer
from scene_render066 import scene
from glb_preview060 import raster
from program_adapters import safe_path
BAD="Nie wydzieliłem obiektu GLB. Wymagam jednoznacznej nazwy w kompletnej statycznej scenie, bez animacji, rozszerzeń, nieznanych metadanych i współdzielonych bloków z niepotrzebną geometrią. Wybrany obiekt musi zawierać geometrię i być częścią większego modelu. Oryginał zachowany."
P=re.compile(r"(?iu)(?:wydziel|wyodrębnij|wyodrebnij|wyeksportuj)\s+(?:obiekt|zespół|zespol)\s+([A-Za-z0-9_-]{1,80})\s+(?:wraz\s+z\s+podobiektami\s+)?z\s+(?:modelu\s+)?GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+jako\s+(?:osobny|oddzielny)\s+model[?!]?")
def request(text):
 m=P.fullmatch(text.strip());return (m[2],m[1]) if m else None
def need(b):
 if not b:raise ValueError(BAD)
def sha(x):return hashlib.sha256(x).hexdigest()
def build(raw,name):
 doc,chunk=parse(raw);n=struct.unpack_from("<I",raw,12)[0];need(n<=80000 and "extras" not in doc)
 json.loads(raw[20:20+n],object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError(BAD)))
 graph(doc);before,metrics,_=scene(raw);nodes=doc["nodes"];records,total=ranges(doc);need(total==len(before) and len(records)==len(nodes))
 for rec in records.values():local_delta(rec["world"],(0,0,0))
 hit=[i for i in records if nodes[i].get("name")==name];need(len(hit)==1);i=hit[0];r=records[i];start,end=r["start"],r["end"];need(0<end-start<len(before))
 parent={c:k for k,p in enumerate(nodes) for c in p.get("children",[])}
 ancestors=[];a=i
 while a in parent:a=parent[a];ancestors.append(a)
 sub=set();todo=[i]
 while todo:
  k=todo.pop();need(k not in sub);sub.add(k);todo.extend(nodes[k].get("children",[]))
 keep=sorted(sub|set(ancestors));node_map={k:j for j,k in enumerate(keep)};new_nodes=[]
 for k in keep:
  node=copy.deepcopy(nodes[k])
  if k not in sub:node.pop("mesh",None)
  if "children" in node:node["children"]=[node_map[c] for c in node["children"] if c in node_map]
  new_nodes.append(node)
 doc["nodes"]=new_nodes;doc["scenes"][0]["nodes"]=[node_map[ancestors[-1] if ancestors else i]]
 arrays,used=graph(doc);oldbin=chunk[8:];bs=integer(doc["buffers"][0]["byteLength"]);need(0<=len(oldbin)-bs<=3)
 spans=[]
 for view in arrays["bufferViews"]:
  s=integer(view.get("byteOffset",0));n=integer(view["byteLength"]);need(view["buffer"]==0 and n>0 and s+n<=bs);spans.append((s,s+n))
 ordered=sorted(spans);need(all(a[1]<=b[0] for a,b in zip(ordered,ordered[1:])))
 # A retained whole view may contain interleaved attributes; do not retain
 # bytes known to belong to an excluded accessor or image in the same view.
 for kind in ("accessors","images"):
  for k,row in enumerate(arrays[kind]):
   if k not in used[kind]:need(row["bufferView"] not in used["bufferViews"])
 remap={k:{i:j for j,i in enumerate(sorted(used[k]))} for k in KINDS};inverse={k:{j:i for i,j in remap[k].items()} for k in KINDS};compact=bytearray()
 for kind in KINDS:
  if kind not in doc:continue
  rows=[]
  for k in sorted(used[kind]):
   row=copy.deepcopy(arrays[kind][k])
   for owner,key,target in refs(kind,row):owner[key]=remap[target][owner[key]]
   if kind=="bufferViews":
    compact.extend(b"\0"*((-len(compact))%4));row["byteOffset"]=len(compact);a,b=spans[k];compact.extend(oldbin[a:b])
   rows.append(row)
  if rows:doc[kind]=rows
  else:doc.pop(kind)
 for p in doc["nodes"]:
  if "mesh" in p:p["mesh"]=remap["meshes"][p["mesh"]]
 compact.extend(b"\0"*((-len(compact))%4));doc["buffers"][0]["byteLength"]=len(compact);out=pack_raw(doc,compact);need(len(out)<=CAP)
 final,binchunk=parse(out);arrays2,used2=graph(final);need(all(len(arrays2[k])==len(used2[k])==len(used[k]) for k in KINDS))
 for kind in KINDS:
  for k,j in remap[kind].items():
   row=copy.deepcopy(arrays2[kind][j]);old=arrays[kind][k]
   for o,key,target in refs(kind,row):o[key]=inverse[target][o[key]]
   if kind=="bufferViews":
    s=row.pop("byteOffset",0);a,b=spans[k];need(binchunk[8+s:8+s+row["byteLength"]]==oldbin[a:b]);old=copy.deepcopy(old);old.pop("byteOffset",None)
   need(row==old)
 after,mm,_=scene(out);need(after==before[start:end])
 png=raster(after,"iso");report={"source_sha256":sha(raw),"output_sha256":sha(out),"node":name,"subtree_nodes":len(sub),"ancestor_transform_nodes":len(ancestors),"scene_triangles_before":len(before),"triangles":len(after),"dimensions_m":mm["dims"],"source_bytes":len(raw),"output_bytes":len(out),"all_retained_resource_bytes_identical":True,"world_geometry_preserved":True,"preview":"geometry_only"}
 f=io.BytesIO()
 with zipfile.ZipFile(f,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",out);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report,allow_nan=False))
 need(len(f.getvalue())<=8*1024*1024);return f.getvalue(),png,report
def answer(r):return f"Wydzieliłem obiekt {r['node']} wraz z jego poddrzewem jako osobny model GLB: {r['triangles']} z {r['scene_triangles_before']} trójkątów sceny. Zachowałem położenie w świecie, transformacje przodków bez ich siatek, geometrię, UV i materiały wybranego obiektu. Pozostałe obiekty i nieużywane zasoby nie są eksportowane. ZIP zawiera nowy model i podgląd geometrii; oryginał zachowany."
def handle(chat,cmd):
 try:
  path=safe_path(chat.s.w.root,cmd[0],{".glb"})
  with path.open("rb") as f:raw=f.read(CAP+1)
  a,png,r=build(raw,cmd[1]);return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(a).decode())
 except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
