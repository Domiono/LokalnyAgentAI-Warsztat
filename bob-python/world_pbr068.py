"""One named node receives local PBR maps at verified world-space tile size."""
import base64,copy,hashlib,io,json,math,re,secrets,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from glb_scene060 import inspect,matrix,multiply,identity,point
from glb_bounds059 import integer
from glb_pbr_bind065 import bind,validate_uv_normal,unique
from glb_index_exact065 import pack_raw
from program_adapters import safe_path
from scene_render066 import scene,recipe,checked
BAD="Nie przygotowałem kopii z materiałem. Podaj trzy lokalne PNG (kolor, normal, ORM), jedną nazwę części modelu GLB i wielkość powtórzenia w cm. Wymagam statycznego GLB, równomiernych prostopadłych UV na tej części, bez ścinania i niejednoznacznych nazw. Oryginały bez zmian."
P=r"([A-Za-z0-9_./-]{1,160}\.png)";G=r"([A-Za-z0-9_./-]{1,160}\.glb)"
REQ=re.compile(r"(?iu)(?:nałóż|naloz|przypisz|osadź|osadz)\s+(?:tekstury\s+|mapy\s+materiału\s+|mapy\s+materialu\s+)?(?:PBR\s+)?(?:basecolor|kolor)\s+"+P+r"\s+normal\s+"+P+r"\s+ORM\s+"+P+r"\s+na\s+(?:część|czesc|element)\s+([A-Za-z0-9_-]{1,80})\s+w\s+modelu\s+"+G+r"\s+(?:i\s+)?(?:powtarzaj|powtórzenie|powtorzenie)\s+co\s+([0-9]{1,3}(?:[.,][0-9]{1,2})?)\s*cm[?!]?")
def request(text):
 m=REQ.fullmatch(text.strip());return m.groups() if m else None
def sha(x):return hashlib.sha256(x).hexdigest()
def need(x):
 if not x:raise ValueError(BAD)
def vecs(doc,buf,index,width):
 a=doc["accessors"][integer(index)];v=doc["bufferViews"][integer(a["bufferView"])];n=integer(a["count"]);off=integer(a.get("byteOffset",0));base=integer(v.get("byteOffset",0));stride=integer(v.get("byteStride",4*width));length=integer(v["byteLength"])
 need(a.get("componentType")==5126 and a.get("type")=="VEC"+str(width) and not a.get("normalized") and "sparse" not in a and 3<=n<=100000 and v.get("buffer")==0 and off%4==base%4==stride%4==0 and 4*width<=stride<=252 and off+(n-1)*stride+4*width<=length and base+length<=doc["buffers"][0]["byteLength"])
 out=[struct.unpack_from("<"+"f"*width,buf,base+off+i*stride) for i in range(n)]
 need(all(all(math.isfinite(x) and abs(x)<10000 for x in p) for p in out));return out
def refs(doc,buf,p,n):
 if "indices" not in p:return list(range(n))
 a=doc["accessors"][integer(p["indices"])];v=doc["bufferViews"][integer(a["bufferView"])];count=integer(a["count"]);step,code={5121:(1,"B"),5123:(2,"H"),5125:(4,"I")}[a["componentType"]];ao=integer(a.get("byteOffset",0));vo=integer(v.get("byteOffset",0));vl=integer(v["byteLength"])
 need(a.get("type")=="SCALAR" and not a.get("normalized") and "sparse" not in a and 3<=count<=60000 and v.get("buffer")==0 and "byteStride" not in v and ao%step==vo%step==0 and ao+count*step<=vl and vo+vl<=doc["buffers"][0]["byteLength"])
 out=[x for (x,) in struct.iter_unpack("<"+code,buf[vo+ao:vo+ao+count*step])];need(max(out)<n);return out
def node_world(doc,name):
 nodes=doc["nodes"];matches=[i for i,n in enumerate(nodes) if n.get("name")==name];need(len(matches)==1)
 seen=set();stack=[(i,identity()) for i in doc["scenes"][0]["nodes"]];target=None
 while stack:
  i,parent=stack.pop();need(i not in seen);seen.add(i);n=nodes[i];m=multiply(parent,matrix(n))
  if i==matches[0]:target=m
  stack.extend((j,m) for j in n.get("children",[]))
 need(target is not None and "mesh" in nodes[matches[0]]);return matches[0],target
def uv_metric(pos,uv,indices):
 need(3<=len(indices)<=60000 and len(indices)%3==0)
 lengths=[]
 for i in range(0,len(indices),3):
  a,b,c=indices[i:i+3];u,v=uv[b][0]-uv[a][0],uv[b][1]-uv[a][1];s,t=uv[c][0]-uv[a][0],uv[c][1]-uv[a][1];det=u*t-v*s;need(abs(det)>1e-10)
  x=[j-k for j,k in zip(pos[b],pos[a])];y=[j-k for j,k in zip(pos[c],pos[a])]
  du=[(t*j-v*k)/det for j,k in zip(x,y)];dv=[(u*k-s*j)/det for j,k in zip(x,y)]
  su=math.sqrt(sum(j*j for j in du));sv=math.sqrt(sum(j*j for j in dv));need(.0001<=su<=100 and .0001<=sv<=100 and abs(sum(j*k for j,k in zip(du,dv)))<=1e-4*su*sv)
  if lengths:need(abs(su-lengths[0])<=1e-3*lengths[0] and abs(sv-lengths[1])<=1e-3*lengths[1])
  else:lengths=[su,sv]
 return lengths
def prepare(raw,maps,node,period):
 need(.005<=period<=10 and len(maps)==3 and len(raw)+sum(map(len,maps))<=CAP)
 doc,bc=parse(raw);n=struct.unpack_from("<I",raw,12)[0];need(n<=80000)
 json.loads(raw[20:20+n],object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError(BAD)))
 prefix=bc[8:];old=copy.deepcopy(doc);before=[];metrics={};inspect(lambda i,n:raw[i:i+n],len(raw),triangles=before,metrics=metrics)
 target,m=node_world(doc,node);node0=doc["nodes"][target];mesh=copy.deepcopy(doc["meshes"][integer(node0["mesh"])])
 need(len(mesh["primitives"])==1)
 p=mesh["primitives"][0];attrs=p["attributes"];need(p.get("mode",4)==4 and "COLOR_0" not in attrs and "NORMAL" in attrs and "TEXCOORD_0" in attrs)
 if "material" in p:need(doc["materials"][integer(p["material"])].get("alphaMode","OPAQUE")=="OPAQUE")
 pos=vecs(doc,prefix,attrs["POSITION"],3);uv=vecs(doc,prefix,attrs["TEXCOORD_0"],2);need(len(pos)==len(uv));world=[point(m,v) for v in pos];indices=refs(doc,prefix,p,len(pos));su,sv=uv_metric(world,uv,indices)
 scale=[su/period,sv/period];need(all(.0001<=v<=10000 for v in scale))
 newuv=[struct.unpack("<2f",struct.pack("<2f",u*scale[0],v*scale[1])) for u,v in uv];need(all(all(math.isfinite(x) and abs(x)<10000 for x in v) for v in newuv))
 au,av=uv_metric(world,newuv,indices);need(abs(au-period)<=period*.001 and abs(av-period)<=period*.001)
 # Keep source arrays and bytes exactly. Append one new UV accessor, mesh and material.
 data=bytearray(prefix);offset=len(data);data.extend(b"".join(struct.pack("<2f",*v) for v in newuv));vi=len(doc["bufferViews"]);doc["bufferViews"].append({"buffer":0,"byteOffset":offset,"byteLength":len(data)-offset,"target":34962})
 ai=len(doc["accessors"]);doc["accessors"].append({"bufferView":vi,"componentType":5126,"count":len(newuv),"type":"VEC2"});attrs["TEXCOORD_0"]=ai
 name="bob_world_pbr_"+str(target);mats=doc.setdefault("materials",[]);need(not any(v.get("name")==name for v in mats));mat=len(mats);mats.append({"name":name});p["material"]=mat
 node0["mesh"]=len(doc["meshes"]);doc["meshes"].append(mesh);doc["buffers"][0]["byteLength"]=len(data)
 report={"source_sha256":sha(raw),"source_bin_sha256":sha(prefix),"node":node,"node_index":target,"primitive_material":name,"texture_period_m":period,"verified_m_per_uv":[au,av],"uv_multiplier":scale,"uv_count":len(newuv),"map_sha256":[sha(v) for v in maps],"original_geometry_unchanged":True,"model_invoked":False}
 extras=doc.setdefault("extras",{});need(isinstance(extras,dict) and "bob_world_pbr068" not in extras);extras["bob_world_pbr068"]=report
 intermediate=pack_raw(doc,data);out,png,proof=bind(intermediate,maps,name);need(proof["preview"]=="basecolor_uv0")
 final,bin= parse(out);after=[];inspect(lambda i,n:out[i:i+n],len(out),triangles=after);need(before==after and bin[8:8+len(prefix)]==prefix)
 need(final["meshes"][:len(old["meshes"])]==old["meshes"] and final["accessors"][:len(old["accessors"])]==old["accessors"] and final.get("materials",[])[:len(old.get("materials",[]))]==old.get("materials",[]) and all(v==old["nodes"][i] for i,v in enumerate(final["nodes"]) if i!=target))
 # Ensure actually portable full PBR Blender job, same validated textured GLB.
 scene(out);r=recipe(out,"threequarter","studio");checked(out,r);z=io.BytesIO()
 with zipfile.ZipFile(z,"w",zipfile.ZIP_DEFLATED) as a:a.writestr("model.glb",out);a.writestr("render.json",json.dumps(r,sort_keys=True));a.writestr("preview.png",png)
 return z.getvalue(),png,r,report
def answer(report):
 return f"Nałożyłem trzy lokalne mapy PBR tylko na część {report['node']}. Jedno powtórzenie tekstury zajmuje {report['texture_period_m']*100:g} cm w rzeczywistych wymiarach modelu; sprawdziłem UV w obu kierunkach. Geometria, pozostałe części i oryginały bez zmian. Podgląd pokazuje rzeczywiste mapowanie koloru, nie pełne PBR. ZIP zawiera zmieniony GLB i gotowe zadanie renderu; w Windows możesz potwierdzić lokalny Blender, by zobaczyć pełny render materiału."
def handle(chat,cmd):
 try:
  a,n,o,node,path,period=cmd;need(len({a.casefold(),n.casefold(),o.casefold()})==3)
  def read(rel,ext,cap=CAP):
   p=safe_path(chat.s.w.root,rel,{ext})
   with p.open("rb") as f:return f.read(cap+1)
  raw=read(path,".glb");remaining=CAP-len(raw);maps=[]
  for p in (a,n,o):
   need(remaining>=33);v=read(p,".png",remaining);maps.append(v);remaining-=len(v)
  blob,png,r,report=prepare(raw,maps,node,float(period.replace(",","."))/100)
  anchor={"kind":"local_scene_render066","job_id":secrets.token_hex(12),"recipe":r,"archive_sha256":sha(blob)}
  return chat.result(answer(report),anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(blob).decode())
 except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
