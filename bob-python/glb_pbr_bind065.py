"""Non-destructive PBR texture binding to one named static GLB material."""
import base64,copy,hashlib,io,json,math,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from glb_scene060 import inspect
from glb_bounds059 import integer
from glb_preview060 import raster
from png_alpha056 import decode
from program_adapters import safe_path
BAD="Nie przygotowałem kopii GLB. Wymagam jednego materiału o podanej nazwie, statycznego samodzielnego GLB 2.0 z UV0 float i normalnymi oraz trzech nieprzezroczystych PNG RGB/RGBA 8-bit o tych samych wymiarach (do 1024² pikseli). Oryginały bez zmian."
P=r"([A-Za-z0-9_./-]{1,160}\.png)"
G=r"([A-Za-z0-9_./-]{1,160}\.glb)"
def request(text):
 m=re.fullmatch(r"(?iu)(?:nałóż|naloz|przypisz|osadź|osadz)\s+(?:tekstury\s+)?PBR\s+(?:basecolor|kolor)\s+"+P+r"\s+normal\s+"+P+r"\s+ORM\s+"+P+r"\s+na\s+materia[łl]\s+([A-Za-z0-9_-]{1,80})\s+w\s+modelu\s+"+G+r"[?!]?",text.strip())
 return m.groups() if m else None
def sha(x):return hashlib.sha256(x).hexdigest()
def get(arr,index):
 row=arr[integer(index)]
 if not isinstance(row,dict):raise ValueError(BAD)
 return row
def unique(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError(BAD)
  out[k]=v
 return out
def visible_meshes(doc):
 indices=set();seen=set();pending=list(doc["scenes"][0]["nodes"])
 while pending:
  i=integer(pending.pop())
  if i in seen:continue
  if len(seen)>=1000:raise ValueError(BAD)
  seen.add(i);n=get(doc["nodes"],i)
  if "mesh" in n:indices.add(integer(n["mesh"]))
  pending.extend(n.get("children",[]))
 return indices
def validate_uv_normal(doc,buf,material):
 access,views=doc["accessors"],doc["bufferViews"];used=0;count_primitives=0;visible=visible_meshes(doc);visible_count=0
 for mesh_index,mesh in enumerate(doc["meshes"]):
  for p in mesh["primitives"]:
   if "material" not in p:continue
   if integer(p["material"])!=material:continue
   if p.get("mode",4)!=4 or "COLOR_0" in p["attributes"]:raise ValueError(BAD)
   attrs=p["attributes"];count=integer(get(access,attrs["POSITION"])["count"])
   if not 1<=count<=300000:raise ValueError(BAD)
   count_primitives+=1;visible_count+=mesh_index in visible
   for name,width in (("TEXCOORD_0",2),("NORMAL",3)):
    a=get(access,attrs[name]);v=get(views,a["bufferView"])
    if a.get("componentType")!=5126 or a.get("type")!="VEC"+str(width) or a.get("normalized",False) or "sparse" in a or integer(a["count"])!=count or v.get("buffer")!=0:raise ValueError(BAD)
    offset=integer(a.get("byteOffset",0));vo=integer(v.get("byteOffset",0));length=integer(v["byteLength"]);stride=integer(v.get("byteStride",4*width));span=(count-1)*stride+4*width
    if offset%4 or vo%4 or not 4*width<=stride<=252 or stride%4 or offset+span>length or vo+length>doc["buffers"][0]["byteLength"] or used+span>8_000_000:raise ValueError(BAD)
    used+=span
    for j in range(count):
     q=struct.unpack_from("<"+"f"*width,buf,vo+offset+j*stride)
     if not all(math.isfinite(x) and abs(x)<10000 for x in q):raise ValueError(BAD)
     if name=="NORMAL" and not .5<=sum(x*x for x in q)<=1.5:raise ValueError(BAD)
 if not count_primitives or not visible_count:raise ValueError(BAD)
 return count_primitives
def bind(raw,maps,material_name):
 if len(maps)!=3 or sum(map(len,maps))+len(raw)>CAP:raise ValueError(BAD)
 dimensions=None
 for image in maps:
  w,h,ch,_,_,counts=decode(image)
  if ch not in (3,4) or counts!=(0,0,w*h) or dimensions not in (None,(w,h)):raise ValueError(BAD)
  dimensions=w,h
 doc,bc=parse(raw)
 if struct.unpack_from("<I",raw,12)[0]>80000:raise ValueError(BAD)
 json.loads(raw[20:20+struct.unpack_from("<I",raw,12)[0]].decode("utf8"),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError(BAD)))
 original=copy.deepcopy(doc)
 if len(bc)<8 or struct.unpack_from("<I4s",bc)!=(len(bc)-8,b"BIN\0"):raise ValueError(BAD)
 prefix=bc[8:]
 original_length=integer(doc["buffers"][0]["byteLength"])
 if not 0<=len(prefix)-original_length<=3:raise ValueError(BAD)
 matches=[i for i,m in enumerate(doc.get("materials",[])) if isinstance(m,dict) and m.get("name")==material_name]
 if len(matches)!=1:raise ValueError(BAD)
 selected=matches[0];material=doc["materials"][selected]
 if material.get("alphaMode","OPAQUE")!="OPAQUE":raise ValueError(BAD)
 primitive_count=validate_uv_normal(doc,prefix,selected)
 old={};inspect(lambda i,n:raw[i:i+n],len(raw),metrics=old)
 data=bytearray(prefix);ids=[];offsets=[]
 for blob in maps:
  data.extend(b"\0"*((-len(data))%4));offset=len(data);offsets.append(offset);data.extend(blob)
  v=len(doc["bufferViews"]);doc["bufferViews"].append({"buffer":0,"byteOffset":offset,"byteLength":len(blob)})
  images=doc.setdefault("images",[]);textures=doc.setdefault("textures",[])
  image_id=len(images);images.append({"bufferView":v,"mimeType":"image/png"})
  ids.append(len(textures));textures.append({"source":image_id})
 data.extend(b"\0"*((-len(data))%4));doc["buffers"][0]["byteLength"]=len(data)
 color,normal,orm=ids
 pbr=material.setdefault("pbrMetallicRoughness",{})
 pbr.update(baseColorFactor=[1,1,1,1],baseColorTexture={"index":color,"texCoord":0},metallicFactor=1,roughnessFactor=1,metallicRoughnessTexture={"index":orm,"texCoord":0})
 material["normalTexture"]={"index":normal,"texCoord":0,"scale":1}
 material["occlusionTexture"]={"index":orm,"texCoord":0,"strength":1}
 js=json.dumps(doc,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4)
 total=28+len(js)+len(data)
 if total>CAP:raise ValueError(BAD)
 out=struct.pack("<4sIII4s",b"glTF",2,total,len(js),b"JSON")+js+struct.pack("<I4s",len(data),b"BIN\0")+data
 parsed,next_bc=parse(out);new={}
 if next_bc[8:8+len(prefix)]!=prefix:raise ValueError(BAD)
 for p,blob in zip(offsets,maps):
  if next_bc[8+p:8+p+len(blob)]!=blob:raise ValueError(BAD)
 if parsed["meshes"]!=original["meshes"] or parsed["accessors"]!=original["accessors"] or parsed["nodes"]!=original["nodes"] or any(m!=original["materials"][i] for i,m in enumerate(parsed["materials"]) if i!=selected):raise ValueError(BAD)
 tris=[];inspect(lambda i,n:out[i:i+n],len(out),triangles=tris,metrics=new)
 if any(new[k]!=old[k] for k in ("dims","lo","hi","triangles","positions","instances","primitives")):raise ValueError(BAD)
 surfaces=[];colored=[]
 try:
  inspect(lambda i,n:out[i:i+n],len(out),triangles=colored,surfaces=surfaces)
  image=raster(colored,"iso",surfaces);preview="basecolor_uv0"
 except (ValueError,TypeError,KeyError,IndexError,struct.error,zlib.error):
  image=raster(tris,"iso");preview="geometry_only"
 report={"material":material_name,"selected_material_index":selected,"primitives_in_material":primitive_count,"triangles":new["triangles"],"dimensions_m":new["dims"],"texture_size":dimensions,"source_sha256":sha(raw),"original_bin_prefix_sha256":sha(prefix),"embedded_sha256":dict(zip(("basecolor","normal","orm"),map(sha,maps))),"texture_indices":dict(zip(("basecolor","normal","orm"),ids)),"preview":preview,"normal_convention":"OpenGL +Y assumed; not tested","orm_convention":"R occlusion, G roughness, B metallic; preserved raw pixels"}
 return out,image,report
def answer(r):
 return f"Przygotowałem kopię GLB z trzema mapami PBR w materiale {r['material']}: {r['texture_size'][0]} × {r['texture_size'][1]} px, {r['primitives_in_material']} prymitywów z UV0. Zachowałem geometrię, pozostałe materiały i wcześniejsze bajty BIN. "+("Podgląd koloru UV0; " if r["preview"]=="basecolor_uv0" else "Podgląd geometrii bez koloru; ")+"nie renderowałem pełnego PBR ani nie sprawdziłem kierunku normalnych w silniku. ORM: R AO, G roughness, B metallic. Oryginały bez zmian. Pobierz ZIP."
def handle(chat,cmd):
 try:
  a,n,o,material,path=cmd
  if len({a.casefold(),n.casefold(),o.casefold()})!=3:raise ValueError(BAD)
  def read(rel,ext,cap=CAP):
   p=safe_path(chat.s.w.root,rel,{ext})
   with p.open("rb") as f:return f.read(cap+1)
  raw=read(path,".glb");remaining=CAP-len(raw);maps=[]
  for v in (a,n,o):
   if remaining<33:raise ValueError(BAD)
   blob=read(v,".png",remaining);maps.append(blob);remaining-=len(blob)
  out,image,r=bind(raw,maps,material)
  b=io.BytesIO()
  with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
   z.writestr("model.glb",out);z.writestr("preview.png",image);z.writestr("report.json",json.dumps(r,allow_nan=False))
  return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(image).decode(),model_archive=base64.b64encode(b.getvalue()).decode())
 except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
