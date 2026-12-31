"""Generate missing UV0 via explicit local planar projection, preserving GLB source data."""
import base64,collections,copy,io,json,math,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from glb_scene060 import inspect
from glb_preview060 import raster
from program_adapters import safe_path
BAD="Nie utworzyłem mapowania UV. Wymagam statycznego samodzielnego GLB 2.0 do 6 MiB, jednej siatki z jednym prymitywem trójkątów bez istniejących UV0, niezerowego rzutu wybranej płaszczyzny XY, XZ lub YZ. Oryginał bez zmian."
AX={"XY":(0,1),"XZ":(0,2),"YZ":(1,2)}
def request(text):
 m=re.fullmatch(r"(?iu)(?:utwórz|utworz|zbuduj|wygeneruj)\s+(?:płaskie|plaskie)\s+UV\s+(?:dla|w)\s+GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+(?:na płaszczyźnie|na plaszczyznie)\s+(XY|XZ|YZ)[?!]?",text.strip())
 return (m[1],m[2].upper()) if m else None
def build(raw,axis):
 doc,chunk=parse(raw);n=struct.unpack_from("<I",raw,12)[0]
 if n>80000:raise ValueError(BAD)
 def unique(pairs):
  d={}
  for k,v in pairs:
   if k in d:raise ValueError(BAD)
   d[k]=v
  return d
 json.loads(raw[20:20+n],object_pairs_hook=unique)
 before=[];m={};inspect(lambda i,n:raw[i:i+n],len(raw),triangles=before,metrics=m)
 if axis not in AX or len(doc["meshes"])!=1 or len(doc["meshes"][0]["primitives"])!=1 or len(before)>10000:raise ValueError(BAD)
 p=doc["meshes"][0]["primitives"][0];attrs=p["attributes"]
 if "TEXCOORD_0" in attrs or p.get("mode",4)!=4:raise ValueError(BAD)
 buf=chunk[8:];a=doc["accessors"][attrs["POSITION"]];v=doc["bufferViews"][a["bufferView"]];count=a["count"];stride=v.get("byteStride",12);base=v.get("byteOffset",0)+a.get("byteOffset",0)
 if not 3<=count<=100000:raise ValueError(BAD)
 pos=[struct.unpack_from("<3f",buf,base+i*stride) for i in range(count)]
 if any(not all(math.isfinite(x) and abs(x)<=10000 for x in p) for p in pos):raise ValueError(BAD)
 if "indices" in p:
  a=doc["accessors"][p["indices"]];v=doc["bufferViews"][a["bufferView"]];base=v.get("byteOffset",0)+a.get("byteOffset",0);step,code={5121:(1,"B"),5123:(2,"H"),5125:(4,"I")}[a["componentType"]]
  indices=[x for (x,) in struct.iter_unpack("<"+code,buf[base:base+a["count"]*step])]
 else:indices=list(range(count))
 if not indices or len(indices)%3:raise ValueError(BAD)
 A,B=AX[axis];lo=[min(pos[i][k] for i in indices) for k in (A,B)];hi=[max(pos[i][k] for i in indices) for k in (A,B)]
 if any(b-a<1e-8 for a,b in zip(lo,hi)):raise ValueError(BAD)
 uv=[tuple(max(0,min(1,(p[k]-lo[j])/(hi[j]-lo[j]))) for j,k in enumerate((A,B))) for p in pos];uv=[struct.unpack("<2f",struct.pack("<2f",*t)) for t in uv]
 for i in range(0,len(indices),3):
  a,b,c=[uv[j] for j in indices[i:i+3]]
  if abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))<1e-10:raise ValueError(BAD)
 data=bytearray(buf);offset=len(data);data.extend(b"".join(struct.pack("<2f",*u) for u in uv))
 vi=len(doc["bufferViews"]);doc["bufferViews"].append({"buffer":0,"byteOffset":offset,"byteLength":len(data)-offset,"target":34962})
 ai=len(doc["accessors"]);doc["accessors"].append({"bufferView":vi,"componentType":5126,"count":count,"type":"VEC2"});attrs["TEXCOORD_0"]=ai;doc["buffers"][0]["byteLength"]=len(data)
 js=json.dumps(doc,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode();js+=b" "*((-len(js))%4);size=28+len(js)+len(data)
 if size>CAP:raise ValueError(BAD)
 out=struct.pack("<4sIII4s",b"glTF",2,size,len(js),b"JSON")+js+struct.pack("<I4s",len(data),b"BIN\0")+data
 after=[];a={};inspect(lambda i,n:out[i:i+n],len(out),triangles=after,metrics=a)
 if before!=after or bytes(data[:offset])!=buf:raise ValueError(BAD)
 png=raster(after,"iso");r={"axis_local":axis,"uv_count":count,"triangles":len(indices)//3,"scene_triangles":len(after),"projection_bounds":[lo,hi],"bin_prefix_unchanged":True,"uv_byte_offset":offset,"uv_range":[0,1],"notes":"Planar local projection, zero-area projected triangles rejected. No overlap/island guarantee, no automatic complex UV unwrap, geometry unchanged."}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:z.writestr("model.glb",out);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
 return b.getvalue(),png,r
def answer(r):return f"Dodałem płaskie UV0 na płaszczyźnie {r['axis_local']} lokalnej siatki: {r['uv_count']} współrzędnych, {r['triangles']} trójkątów. Rzut bez trójkątów o zerowej powierzchni UV, geometria i oryginalny BIN zachowane. To nie jest automatyczne rozwijanie złożonych obiektów ani potwierdzenie braku nakładających się wysp. Oryginał bez zmian."
def handle(chat,cmd):
 try:
  path=safe_path(chat.s.w.root,cmd[0],{".glb"})
  with path.open("rb") as f:raw=f.read(CAP+1)
  a,png,r=build(raw,cmd[1]);return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(a).decode())
 except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
