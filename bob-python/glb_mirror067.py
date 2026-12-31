"""Bake local planar mirror of a dense static primitive with winding, normals and tangent handedness."""
import base64,copy,hashlib,io,json,math,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from glb_scene060 import inspect,matrix,point
from glb_bounds059 import integer
from glb_index_exact065 import width,pack_raw,unique
from glb_preview060 import raster
from program_adapters import safe_path
BAD="Nie odbiłem modelu GLB. Wymagam statycznej samodzielnej siatki z jednym prymitywem trójkątów, gęstych atrybutów float32 (pozycje i normalne), jednej sceny i jednego węzła bez dzieci, prawidłowej transformacji oraz do 20 tys. trójkątów/6 MiB. Oryginał bez zmian."
RE=re.compile(r"(?iu)(?:odbij|skopiuj)\s+lustrzanie\s+(?:model\s+)?GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+(?:względem|wzgledem)\s+(?:lokalnej\s+)?(?:płaszczyzny|plaszczyzny)\s+([XYZ])\s*=\s*0[?!]?")
def request(text):
 m=RE.fullmatch(text.strip())
 return (m[1],m[2].upper()) if m else None
def sha(x):return hashlib.sha256(x).hexdigest()
def get(arr,i):return arr[integer(i)]
def det(m):
 return m[0]*(m[5]*m[10]-m[9]*m[6])-m[4]*(m[1]*m[10]-m[9]*m[2])+m[8]*(m[1]*m[6]-m[5]*m[2])
def build(raw,axis):
 if axis not in ("X","Y","Z"):raise ValueError(BAD)
 k="XYZ".index(axis);doc,chunk=parse(raw);n=struct.unpack_from("<I",raw,12)[0]
 if n>80000 or len(chunk)<8 or struct.unpack_from("<I4s",chunk)!=(len(chunk)-8,b"BIN\0"):raise ValueError(BAD)
 json.loads(raw[20:20+n],object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError(BAD)))
 if len(doc["nodes"])!=1 or doc["scenes"][0]["nodes"]!=[0] or doc["nodes"][0].get("children") or doc["nodes"][0].get("mesh")!=0 or len(doc["meshes"])!=1 or len(doc["meshes"][0]["primitives"])!=1:raise ValueError(BAD)
 m=matrix(doc["nodes"][0]);determinant=det(m)
 if not 1e-8<determinant<1e8:raise ValueError(BAD)
 before=[];inspect(lambda i,n:raw[i:i+n],len(raw),triangles=before)
 p=doc["meshes"][0]["primitives"][0];attrs=p["attributes"]
 if not {"POSITION","NORMAL"}<=attrs.keys() or not 2<=len(attrs)<=12 or p.get("mode",4)!=4:raise ValueError(BAD)
 old=copy.deepcopy(doc);buf=chunk[8:];bs=integer(doc["buffers"][0]["byteLength"]);views=doc["bufferViews"];access=doc["accessors"]
 count=integer(get(access,attrs["POSITION"])["count"])
 if not 3<=count<=100000:raise ValueError(BAD)
 def values(index,w):
  a=get(access,index);v=get(views,a["bufferView"]);o=integer(a.get("byteOffset",0));off=integer(v.get("byteOffset",0));size=integer(v["byteLength"]);stride=integer(v.get("byteStride",w));span=(count-1)*stride+w
  if integer(a["count"])!=count or v["buffer"]!=0 or o%4 or off%4 or not w<=stride<=252 or stride%4 or o+span>size or off+size>bs:raise ValueError(BAD)
  return [buf[off+o+j*stride:off+o+j*stride+w] for j in range(count)]
 if len(raw)+sum(width(name,get(access,i))*count for name,i in attrs.items())>CAP:raise ValueError(BAD)
 fields={};source={}
 for name,i in attrs.items():
  a=get(access,i);w=width(name,a);source[name]=values(i,w)
  field=[]
  for b in source[name]:
   v=list(struct.unpack("<"+"f"*(w//4),b))
   if not all(math.isfinite(x) and abs(x)<=10000 for x in v):raise ValueError(BAD)
   if name in ("NORMAL","TANGENT") and not .98<=sum(x*x for x in v[:3])<=1.02:raise ValueError(BAD)
   if name=="TANGENT" and v[3] not in (-1,1):raise ValueError(BAD)
   if name in ("POSITION","NORMAL","TANGENT"):
    v[k]=-v[k]
    if name=="TANGENT":v[3]=-v[3]
    b=struct.pack("<"+"f"*len(v),*v)
   field.append(b)
  fields[name]=(w,a["type"],field)
 indexed="indices" in p
 if indexed:
  a=get(access,p["indices"]);v=get(views,a["bufferView"]);step,code={5121:(1,"B"),5123:(2,"H"),5125:(4,"I")}[a["componentType"]];c=integer(a["count"])
  o=integer(a.get("byteOffset",0));off=integer(v.get("byteOffset",0));size=integer(v["byteLength"])
  if a.get("type")!="SCALAR" or a.get("normalized",False) or "sparse" in a or v["buffer"]!=0 or "byteStride" in v or c%3 or o+c*step>size or off+size>bs or o%step or off%step:raise ValueError(BAD)
  order=list(struct.unpack_from("<"+code*c,buf,off+o))
  if not order or max(order)>=count:raise ValueError(BAD)
 else:order=list(range(count))
 if len(order)!=len(before)*3 or len(order)%3:raise ValueError(BAD)
 mirrored=[v for j in range(0,len(order),3) for v in (order[j],order[j+2],order[j+1])]
 data=bytearray(buf)
 def append(blob,target):
  data.extend(b"\0"*((-len(data))%4));off=len(data);data.extend(blob);i=len(views);views.append({"buffer":0,"byteOffset":off,"byteLength":len(blob),"target":target});return i
 new_attrs={}
 for name,(w,typ,field) in fields.items():
  selected=range(count) if indexed else mirrored
  payload=b"".join(field[j] for j in selected);vi=append(payload,34962);a={"bufferView":vi,"componentType":5126,"count":count,"type":typ}
  if name=="POSITION":
   pts=list(struct.iter_unpack("<3f",payload));a["min"]=[min(t[d] for t in pts) for d in range(3)];a["max"]=[max(t[d] for t in pts) for d in range(3)]
  new_attrs[name]=len(access);access.append(a)
 p["attributes"]=new_attrs
 if indexed:
  code="H" if count<=65535 else "I";ct=5123 if code=="H" else 5125;vi=append(struct.pack("<"+code*len(mirrored),*mirrored),34963)
  p["indices"]=len(access);access.append({"bufferView":vi,"componentType":ct,"count":len(mirrored),"type":"SCALAR","min":[min(mirrored)],"max":[max(mirrored)]})
 data.extend(b"\0"*((-len(data))%4));doc["buffers"][0]["byteLength"]=len(data)
 out=pack_raw(doc,data);after=[];inspect(lambda i,n:out[i:i+n],len(out),triangles=after)
 expected=[point(m,struct.unpack("<3f",fields["POSITION"][2][j])) for j in mirrored]
 if len(after)!=len(before) or any(abs(x-y)>1e-7 for i,t in enumerate(after) for j,v in enumerate(t) for x,y in zip(v,expected[i*3+j])):raise ValueError(BAD)
 if data[:len(buf)]!=buf or any(doc.get(x)!=old.get(x) for x in ("nodes","scenes","materials","textures","images","samplers")):raise ValueError(BAD)
 png=raster(after,"iso");report={"source_sha256":sha(raw),"output_sha256":sha(out),"original_bin_prefix_sha256":sha(buf),"mirror_plane_local":axis+"=0","triangles":len(after),"indexed_source":indexed,"attributes":sorted(attrs),"winding_reversed":True,"normal_reflected":True,"tangent_sign_flipped":"TANGENT" in attrs,"texture_coordinates_preserved":True,"notes":"Baked local reflection, source transforms and material assets unchanged. No physics or bilateral fit guarantee."}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",out);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report))
 return b.getvalue(),png,report
def answer(r):return f"Utworzyłem lustrzaną kopię GLB względem lokalnej płaszczyzny {r['mirror_plane_local']}: {r['triangles']} trójkątów. Odbiłem pozycje i normalne, odwróciłem kolejność wierzchołków ścian; UV i materiały zachowane. Odbicie zapisane w geometrii, nie w ujemnej skali. Podgląd bez tekstur; oryginał bez zmian."
def handle(chat,cmd):
 try:
  path=safe_path(chat.s.w.root,cmd[0],{".glb"})
  with path.open("rb") as f:raw=f.read(CAP+1)
  a,png,r=build(raw,cmd[1]);return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(a).decode())
 except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
