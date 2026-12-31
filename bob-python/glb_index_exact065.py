"""Lossless vertex indexing of static non-indexed GLB TRIANGLES primitives."""
import base64,copy,io,json,math,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from glb_bounds059 import integer
from glb_scene060 import inspect
from glb_preview060 import raster
from program_adapters import safe_path
BAD="Nie przygotowałem kopii GLB. Obsługuję samodzielny statyczny GLB 2.0 do 6 MiB, rozłączne zakresy BIN i nieindeksowane TRIANGLES z gęstymi atrybutami float32. Nie zmieniam animacji, skinningu, morphów ani rozszerzeń. Oryginał bez zmian."
SAME="Nie znalazłem nieindeksowanej siatki z bezpiecznym zyskiem bajtów przy łączeniu identycznych wierzchołków. Nie utworzyłem kopii."
def request(t):
 m=re.fullmatch(r"(?iu)(?:zoptymalizuj|zindeksuj)\s+(?:bezstratnie\s+)?(?:wierzchołki|wierzcholki|siatkę|siatke)\s+GLB\s+(?:w\s+pliku\s+)?([A-Za-z0-9_./-]{1,160}\.glb)[?!]?",t.strip())
 return m[1] if m else None
def get(a,i):
 row=a[integer(i)]
 if not isinstance(row,dict):raise ValueError(BAD)
 return row
def unique(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError(BAD)
  out[k]=v
 return out
def width(name,a):
 if a.get("componentType")!=5126 or a.get("normalized",False) or "sparse" in a:raise ValueError(BAD)
 t=a.get("type")
 if name in ("POSITION","NORMAL") and t=="VEC3":return 12
 if name=="TANGENT" and t=="VEC4":return 16
 if re.fullmatch(r"TEXCOORD_[0-3]",name) and t=="VEC2":return 8
 if re.fullmatch(r"COLOR_[0-1]",name) and t in ("VEC3","VEC4"):return 12 if t=="VEC3" else 16
 raise ValueError(BAD)
def pack_raw(doc,data):
 js=json.dumps(doc,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4);total=28+len(js)+len(data)
 if total>CAP:raise ValueError(BAD)
 return struct.pack("<4sIII4s",b"glTF",2,total,len(js),b"JSON")+js+struct.pack("<I4s",len(data),b"BIN\0")+data
def optimize(raw):
 doc,bc=parse(raw);n=struct.unpack_from("<I",raw,12)[0]
 if n>80000:raise ValueError(BAD)
 json.loads(raw[20:20+n].decode("utf8"),object_pairs_hook=unique)
 if len(bc)<8 or struct.unpack_from("<I4s",bc)!=(len(bc)-8,b"BIN\0"):raise ValueError(BAD)
 original=copy.deepcopy(doc);oldbin=bc[8:];bs=integer(doc["buffers"][0]["byteLength"]);views=doc["bufferViews"];acc=doc["accessors"]
 if len(doc["buffers"])!=1 or not 0<=len(oldbin)-bs<=3 or not 1<=len(views)<=3000 or not 1<=len(acc)<=3000:raise ValueError(BAD)
 segments=[]
 for i,v in enumerate(views):
  start=integer(v.get("byteOffset",0));length=integer(v["byteLength"])
  if integer(v["buffer"])!=0 or start+length>bs or length<=0:raise ValueError(BAD)
  segments.append((start,start+length))
 ordered=sorted(segments)
 if any(a[1]>b[0] for a,b in zip(ordered,ordered[1:])):raise ValueError(BAD)
 view_access={}
 for i,a in enumerate(acc):
  if "sparse" in a:raise ValueError(BAD)
  if "bufferView" in a:view_access.setdefault(integer(a["bufferView"]),set()).add(i)
 image_views={integer(img["bufferView"]) for img in doc.get("images",[])}
 refs={}
 for m in doc["meshes"]:
  for p in m["primitives"]:
   for i in [*p["attributes"].values()]+([p["indices"]] if "indices" in p else []):
    i=integer(i);refs[i]=refs.get(i,0)+1
 old_metrics={};old_tris=[];inspect(lambda i,n:raw[i:i+n],len(raw),triangles=old_tris,metrics=old_metrics)
 mods={};new_index_data=[];changes=[];skipped=0;total_original=total_unique=vert_bytes_before=vert_bytes_after=0
 for mi,m in enumerate(doc["meshes"]):
  for pi,p in enumerate(m["primitives"]):
   if "indices" in p or p.get("mode",4)!=4:
    skipped+=1;continue
   try:
    attrs=p["attributes"];count=integer(get(acc,attrs["POSITION"])["count"])
    if not 3<=count<=60000 or count%3 or not 1<=len(attrs)<=12:raise ValueError(BAD)
    fields=[];groups={}
    for name,i in sorted(attrs.items()):
     i=integer(i);a=get(acc,i);w=width(name,a);vindex=integer(a["bufferView"]);v=get(views,vindex)
     o=integer(a.get("byteOffset",0));stride=integer(v.get("byteStride",w));start,end=segments[vindex]
     if refs[i]!=1 or integer(a["count"])!=count or vindex in image_views or not w<=stride<=252 or stride%4 or o%4 or o+w>stride or end-start!=stride*count:raise ValueError(BAD)
     fields.append((i,vindex,o,w,stride));groups.setdefault(vindex,[]).append((i,stride))
    for k,g in groups.items():
     if view_access[k]!={i for i,_ in g} or len({s for _,s in g})!=1 or (len(g)>1 and "byteStride" not in views[k]):raise ValueError(BAD)
    table={};first=[];indices=[]
    for j in range(count):
     key=b"".join(oldbin[segments[v][0]+j*s+o:segments[v][0]+j*s+o+w] for _,v,o,w,s in fields)
     if not all(math.isfinite(x[0]) for x in struct.iter_unpack("<f",key)):raise ValueError(BAD)
     ix=table.get(key)
     if ix is None:ix=len(first);table[key]=ix;first.append(j)
     indices.append(ix)
    old_bytes=sum(segments[v][1]-segments[v][0] for v in groups)
    new_bytes=sum(len(first)*g[0][1] for g in groups.values())
    if len(first)>=count or old_bytes<=new_bytes+2*count:raise ValueError(SAME)
   except (ValueError,TypeError,KeyError,IndexError,struct.error,OverflowError):
    skipped+=1;continue
   for v,g in groups.items():
    stride=g[0][1];start=segments[v][0]
    mods[v]=b"".join(oldbin[start+j*stride:start+(j+1)*stride] for j in first)
   for i,_,_,_,_ in fields:acc[i]["count"]=len(first)
   ai=len(acc);vi=len(views)+len(new_index_data)
   acc.append({"bufferView":vi,"componentType":5123,"count":count,"type":"SCALAR","min":[0],"max":[len(first)-1]})
   p["indices"]=ai
   index_blob=struct.pack("<"+"H"*count,*indices)
   new_index_data.append(index_blob)
   changes.append({"mesh":mi,"primitive":pi,"old_vertices":count,"new_vertices":len(first),"vertex_bytes_before":old_bytes,"vertex_and_index_bytes_after":new_bytes+len(index_blob)})
   total_original+=count;total_unique+=len(first);vert_bytes_before+=old_bytes;vert_bytes_after+=new_bytes+len(index_blob)
 if not mods:raise ValueError(SAME)
 data=bytearray()
 for i,(start,end) in enumerate(segments):
  data.extend(b"\0"*((-len(data))%4));blob=mods.get(i,oldbin[start:end]);views[i]["byteOffset"]=len(data);views[i]["byteLength"]=len(blob);data.extend(blob)
 for blob in new_index_data:
  data.extend(b"\0"*((-len(data))%4));views.append({"buffer":0,"byteOffset":len(data),"byteLength":len(blob),"target":34963});data.extend(blob)
 data.extend(b"\0"*((-len(data))%4));doc["buffers"][0]["byteLength"]=len(data)
 out=pack_raw(doc,data)
 if len(out)>=len(raw):raise ValueError(SAME)
 verified,vbc=parse(out);nb=vbc[8:]
 # Non-replaced byte ranges and all topology-expanded attribute bytes are exact.
 for i,(start,end) in enumerate(segments):
  v=verified["bufferViews"][i];offset=v["byteOffset"];length=v["byteLength"]
  if nb[offset:offset+length]!=mods.get(i,oldbin[start:end]):raise ValueError(BAD)
 for k in ("nodes","scenes","materials","textures","images"):
  if original.get(k)!=verified.get(k):raise ValueError(BAD)
 def values(d,b,index,j,w):
  a=get(d["accessors"],index);v=get(d["bufferViews"],a["bufferView"]);stride=v.get("byteStride",w);i=v.get("byteOffset",0)+a.get("byteOffset",0)+j*stride
  return b[i:i+w]
 for change in changes:
  mi,pi=change["mesh"],change["primitive"];p=original["meshes"][mi]["primitives"][pi];q=verified["meshes"][mi]["primitives"][pi]
  ia=get(verified["accessors"],q["indices"]);iv=get(verified["bufferViews"],ia["bufferView"]);indices=struct.unpack_from("<"+"H"*ia["count"],nb,iv["byteOffset"])
  if len(indices)!=change["old_vertices"] or max(indices)>=change["new_vertices"]:raise ValueError(BAD)
  for name,ai in p["attributes"].items():
   w=width(name,get(original["accessors"],ai));new_ai=q["attributes"][name]
   if any(values(original,oldbin,ai,j,w)!=values(verified,nb,new_ai,ix,w) for j,ix in enumerate(indices)):raise ValueError(BAD)
 new_metrics={};new_tris=[];inspect(lambda i,n:out[i:i+n],len(out),triangles=new_tris,metrics=new_metrics)
 if new_tris!=old_tris or any(old_metrics[k]!=new_metrics[k] for k in ("dims","lo","hi","triangles","instances","primitives")):raise ValueError(BAD)
 png=raster(new_tris,"iso");report={"optimized_primitives":len(changes),"skipped_primitives":skipped,"vertices_before":total_original,"vertices_after":total_unique,"vertex_bytes_before":vert_bytes_before,"vertices_indices_bytes_after":vert_bytes_after,"file_before":len(raw),"file_after":len(out),"triangles":new_metrics["triangles"],"dimensions_m":new_metrics["dims"],"changes":changes,"proof":"expanded attribute bytes and world-space triangle order exactly match; no triangle simplification or FPS estimate"}
 return out,png,report
def answer(r):
 return f"Zindeksowałem bezstratnie {r['optimized_primitives']} prymitywów GLB, wierzchołki {r['vertices_before']} → {r['vertices_after']}; bajty wierzchołków z nowymi indeksami {r['vertex_bytes_before']} → {r['vertices_indices_bytes_after']} B. Plik {r['file_before']} → {r['file_after']} B. Wszystkie {r['triangles']} trójkątów i rozwinięte atrybuty UV/normalnych pozostały identyczne; pominięte prymitywy {r['skipped_primitives']}. To nie redukcja trójkątów ani pomiar FPS. Oryginał bez zmian."
def handle(chat,path):
 try:
  p=safe_path(chat.s.w.root,path,{".glb"})
  with p.open("rb") as f:raw=f.read(CAP+1)
  out,png,r=optimize(raw);b=io.BytesIO()
  with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
   z.writestr("model.glb",out);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
  return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(b.getvalue()).decode())
 except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError) as e:
  return chat.result(SAME if str(e)==SAME else BAD)
