"""Non-destructive named-node pivot repair with actual world geometry comparison."""
import base64,copy,hashlib,io,json,math,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from glb_scene060 import inspect,matrix,point
from glb_bounds059 import integer
from glb_pbr_bind065 import unique
from glb_index_exact065 import pack_raw
from world_pbr068 import node_world,vecs,refs
from glb_preview060 import raster,cross,sub
from glb_mirror067 import det
from scene_render066 import scene
from program_adapters import safe_path
from natural_chat import fold
BAD="Nie poprawiłem punktu obrotu. Wymagam jednego nazwanego elementu siatki bez dzieci w statycznym GLB, poprawnych osadzonych obrazów, trójkątów bez zerowej powierzchni i dokładnego punktu na lokalnym obrysie. Oryginał bez zmian."
SAME="Punkt obrotu tej części jest już w wybranym miejscu. Nie utworzyłem kopii ani nie zmieniłem oryginału."
R=re.compile(r"(?iu)(?:ustaw|przenieś|przenies|popraw)\s+(?:punkt\s+obrotu|punkt\s+zaczepienia|pivot)\s+(?:części|czesci|elementu)\s+([A-Za-z0-9_-]{1,80})\s+w\s+modelu\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+(?:na|w)\s+(?:lokalnym?\s+|lokalnej\s+)?(środek podstawy|srodek podstawy|środku podstawy|srodku podstawy|środek góry|srodek gory|lewą krawędź|lewa krawedz|pra[w]ą krawędź|prawa krawedz|środek|srodek)[?!]?")
def request(text):
 m=R.fullmatch(text.strip())
 if not m:return None
 mode={"srodek podstawy":"bottom","srodku podstawy":"bottom","srodek gory":"top","lewa krawedz":"left","prawa krawedz":"right","srodek":"center"}.get(fold(m[3]))
 return (m[1],m[2],mode)
def need(x):
 if not x:raise ValueError(BAD)
def sha(x):return hashlib.sha256(x).hexdigest()
def audit(tris):
 need(1<=len(tris)<=20000)
 for a,b,c in tris:
  v=cross(sub(b,a),sub(c,a));need(sum(x*x for x in v)>1e-24)
def build(raw,label,mode):
 need(mode in ("bottom","top","left","right","center"))
 doc,bc=parse(raw);n=struct.unpack_from("<I",raw,12)[0];need(n<=80000)
 json.loads(raw[20:20+n],object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError(BAD)))
 prefix=bc[8:];old=copy.deepcopy(doc);before,metrics,images=scene(raw);audit(before)
 target,old_world=node_world(doc,label);node=doc["nodes"][target];need(not node.get("children"))
 local=matrix(node);need(1e-8<abs(det(local))<1e8)
 mesh=copy.deepcopy(doc["meshes"][integer(node["mesh"])]);need(1<=len(mesh["primitives"])<=16)
 positions={};allpos=[]
 for p in mesh["primitives"]:
  need(p.get("mode",4)==4)
  ai=integer(p["attributes"]["POSITION"])
  if ai not in positions:positions[ai]=vecs(doc,prefix,ai,3)
  pts=positions[ai];ids=refs(doc,prefix,p,len(pts));need(len(ids)%3==0)
  allpos.extend(pts[i] for i in set(ids))
 need(len(allpos)<=200000)
 low=[min(p[i] for p in allpos) for i in range(3)];high=[max(p[i] for p in allpos) for i in range(3)]
 delta=[(a+b)/2 for a,b in zip(low,high)]
 if mode in ("left","right"):delta[0]=(low if mode=="left" else high)[0]
 if mode in ("bottom","top"):delta[1]=(low if mode=="bottom" else high)[1]
 if max(abs(x) for x in delta)<1e-7:return None
 data=bytearray(prefix);mapped={}
 for oldai,pts in positions.items():
  values=[struct.unpack("<3f",struct.pack("<3f",*(p[i]-delta[i] for i in range(3)))) for p in pts]
  off=len(data);data.extend(b"".join(struct.pack("<3f",*p) for p in values));vi=len(doc["bufferViews"]);doc["bufferViews"].append({"buffer":0,"byteOffset":off,"byteLength":len(data)-off,"target":34962})
  ai=len(doc["accessors"]);doc["accessors"].append({"bufferView":vi,"componentType":5126,"count":len(values),"type":"VEC3","min":[min(p[i] for p in values) for i in range(3)],"max":[max(p[i] for p in values) for i in range(3)]});mapped[oldai]=ai
 for p in mesh["primitives"]:p["attributes"]["POSITION"]=mapped[integer(p["attributes"]["POSITION"])]
 # Original M*T(delta) at the node, matching translated local geometry.
 translation=point(local,delta)
 if "matrix" in node:
  m=list(local);m[12:15]=translation;node["matrix"]=m
 else:node["translation"]=list(translation)
 node["mesh"]=len(doc["meshes"]);doc["meshes"].append(mesh);doc["buffers"][0]["byteLength"]=len(data)
 out=pack_raw(doc,data);after,m,images2=scene(out);audit(after)
 need(len(before)==len(after) and images==images2 and metrics["triangles"]==m["triangles"])
 err=max(abs(x-y) for a,b in zip(before,after) for v,w in zip(a,b) for x,y in zip(v,w));need(err<=1e-5)
 parsed,next_bc=parse(out);need(next_bc[8:8+len(prefix)]==prefix and parsed["meshes"][:len(old["meshes"])]==old["meshes"] and parsed["accessors"][:len(old["accessors"])]==old["accessors"])
 for k in ("materials","images","textures","samplers","scenes"):need(parsed.get(k)==old.get(k))
 need(all(nn==old["nodes"][i] for i,nn in enumerate(parsed["nodes"]) if i!=target))
 _,nw=node_world(parsed,label);desired=point(old_world,delta);actual=point(nw,(0,0,0));need(max(abs(x-y) for x,y in zip(desired,actual))<=1e-8)
 # Ensure all non-POSITION fields of cloned primitives are exactly unchanged.
 for a,b in zip(old["meshes"][integer(old["nodes"][target]["mesh"])]["primitives"],mesh["primitives"]):
  aa,bb=copy.deepcopy(a),copy.deepcopy(b);aa["attributes"].pop("POSITION");bb["attributes"].pop("POSITION");need(aa==bb)
 report={"node":label,"mode_local":mode,"old_pivot_world_m":point(old_world,(0,0,0)),"new_pivot_world_m":actual,"local_shift_m":delta,"original_bounds_local":[low,high],"new_bounds_local":[[x-y for x,y in zip(low,delta)],[x-y for x,y in zip(high,delta)]],"max_world_geometry_error_m":err,"dimensions_m":m["dims"],"triangles":m["triangles"],"degenerate_triangles":0,"embedded_images":images2["embedded_images"],"source_sha256":sha(raw),"output_sha256":sha(out),"source_bin_sha256":sha(prefix),"other_nodes_unchanged":True,"model_invoked":False}
 png=raster(after,"iso");z=io.BytesIO()
 with zipfile.ZipFile(z,"w",zipfile.ZIP_DEFLATED) as a:a.writestr("model.glb",out);a.writestr("preview.png",png);a.writestr("report.json",json.dumps(report))
 return z.getvalue(),png,report
def answer(r):
 x,y,z=r["new_pivot_world_m"]
 return f"Poprawiłem punkt obrotu tylko części {r['node']}: nowy punkt świata X/Y/Z {x:.3f}/{y:.3f}/{z:.3f} m. Pozycje widocznej geometrii zachowane z maksymalną różnicą {r['max_world_geometry_error_m']*1000:.4f} mm, {r['triangles']} trójkątów bez zerowej powierzchni, {r['embedded_images']} osadzonych obrazów sprawdzonych. Pozostałe części, materiały i oryginał bez zmian. Rzeczywisty GLB i pomiar w ZIP; lokalny podgląd geometrii, bez testu działania gry."
def handle(chat,cmd):
 try:
  node,path,mode=cmd;p=safe_path(chat.s.w.root,path,{".glb"})
  with p.open("rb") as f:raw=f.read(CAP+1)
  result=build(raw,node,mode)
  if result is None:return chat.result(SAME)
  blob,png,r=result;return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(blob).decode())
 except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
