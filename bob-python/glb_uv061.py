"""Read actual UV0 and triangle indices from bounded embedded GLB BIN, no image decode."""
import json,re,struct,math
from program_adapters import safe_path
from glb_bounds059 import integer
BAD="Nie potwierdziłem danych UV w pliku GLB 2.0."
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:mapowanie\s+|współrzędne\s+|wspolrzedne\s+)?UV(?:0)?\s+GLB\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.glb)[?!]?",text.strip())
 return m[1] if m else None
def inspect(read,size,metrics=None):
 if not 28<=size<=2**31:raise ValueError(BAD)
 magic,version,declared=struct.unpack("<4sII",read(0,12));n,kind=struct.unpack("<I4s",read(12,8));off=20+n
 if magic!=b"glTF" or version!=2 or declared!=size or kind!=b"JSON" or n>2_000_000 or n%4 or off+8>size:raise ValueError(BAD)
 doc=json.loads(read(20,n).decode("utf-8","strict"));length,kind=struct.unpack("<I4s",read(off,8));base=off+8
 if kind!=b"BIN\0" or length%4 or base+length!=size or not isinstance(doc,dict):raise ValueError(BAD)
 buf,views,acc,meshes=[doc.get(k) for k in ("buffers","bufferViews","accessors","meshes")]
 if not all(isinstance(a,list) for a in (buf,views,acc,meshes)) or len(buf)!=1 or not isinstance(buf[0],dict) or "uri" in buf[0] or len(meshes)>512:raise ValueError(BAD)
 bs=integer(buf[0].get("byteLength"))
 if not 0<=length-bs<=3:raise ValueError(BAD)
 used=vertices=indices=checked=missing=held=bad=outside=triangles=flat=unread_tri=0;rows=[]
 def get(arr,i):
  a=arr[integer(i)]
  if not isinstance(a,dict) or a.get("extensions") or "sparse" in a:raise ValueError(BAD)
  return a
 def block(a,width,step,allow_stride):
  nonlocal used
  count=integer(a.get("count"));v=get(views,a.get("bufferView"));ao=integer(a.get("byteOffset",0));vo=integer(v.get("byteOffset",0));vl=integer(v.get("byteLength"));stride=integer(v.get("byteStride",width))
  if not 1<=count<=300000 or integer(v.get("buffer"))!=0 or vo%step or ao%step or vo+vl>bs or stride<width or stride>252 or stride%step or (not allow_stride and "byteStride" in v):raise ValueError(BAD)
  span=(count-1)*stride+width
  if ao+span>vl or used+span>8_000_000:raise ValueError(BAD)
  used+=span;return read(base+vo+ao,span),count,stride
 for mi,m in enumerate(meshes):
  ps=m.get("primitives") if isinstance(m,dict) else None
  if not isinstance(ps,list) or len(ps)>512:raise ValueError(BAD)
  for pi,p in enumerate(ps):
   if len(rows)>=20:held+=1;continue
   name=f"Siatka {mi+1}, prymityw {pi+1}"
   try:
    if not isinstance(p,dict) or p.get("extensions") or p.get("mode",4)!=4 or not isinstance(p.get("attributes"),dict):raise ValueError(BAD)
    attrs=p["attributes"]
    if "TEXCOORD_0" not in attrs:
     missing+=1;rows.append(name+": brak deklaracji UV0 (nie zawsze potrzebna).");continue
    a=get(acc,attrs["TEXCOORD_0"]);pos=get(acc,attrs["POSITION"]);count=integer(a.get("count"))
    if pos.get("type")!="VEC3" or integer(pos.get("count"))!=count or a.get("type")!="VEC2" or count+vertices>200000:raise ValueError(BAD)
    ct=a.get("componentType")
    if ct==5126 and not a.get("normalized",False):step,fmt,scale=4,"f",1
    elif ct in (5121,5123) and a.get("normalized") is True:step,fmt,scale=(1,"B",255) if ct==5121 else (2,"H",65535)
    else:raise ValueError(BAD)
    data,_,stride=block(a,step*2,step,True)
    if "indices" in p:
     ia=get(acc,p["indices"]);ct=ia.get("componentType")
     if ia.get("type")!="SCALAR" or ct not in (5121,5123,5125) or ia.get("normalized",False):raise ValueError(BAD)
     istep,ifmt={5121:(1,"B"),5123:(2,"H"),5125:(4,"I")}[ct];ic=integer(ia.get("count"))
     if ic+indices>300000 or ic%3:raise ValueError(BAD)
     idat,_,_=block(ia,istep,istep,False);order=[x for (x,) in struct.iter_unpack("<"+ifmt,idat)]
     if max(order)>=count:raise ValueError(BAD)
    else:
     ic=count
     if ic%3 or ic+indices>300000:raise ValueError(BAD)
     order=range(count)
    # Decode all declared UV pairs, but only indexed triangles count toward area.
    uv=[tuple(x/scale for x in struct.unpack_from("<2"+fmt,data,j*stride)) for j in range(count)]
    invalid=sum(not all(math.isfinite(x) for x in q) for q in uv)
    out=sum(all(math.isfinite(x) for x in q) and any(x<0 or x>1 for x in q) for q in uv)
    collapsed=unknown=0
    for j in range(0,ic,3):
     x,y,z=(uv[order[j+k]] for k in range(3))
     if not all(math.isfinite(v) for q in (x,y,z) for v in q):unknown+=1;continue
     collapsed+=((y[0]-x[0])*(z[1]-x[1])-(y[1]-x[1])*(z[0]-x[0]))==0
    checked+=1;vertices+=count;indices+=ic;bad+=invalid;outside+=out;triangles+=ic//3;flat+=collapsed;unread_tri+=unknown
    rows.append(name+f": pary UV0 {count}, niepoprawne liczbowe {invalid}, poza 0–1 {out}; trójkąty z zerowym polem UV {collapsed}/{ic//3}, nieocenione {unknown}.")
   except (ValueError,TypeError,KeyError,IndexError,struct.error,OverflowError,AttributeError):held+=1;rows.append(name+": dane UV0 niepotwierdzone.")
 if metrics is not None:metrics.update(checked=checked,missing=missing,held=held,vertices=vertices,bad=bad,outside=outside,triangles=triangles,flat=flat,unknown=unread_tri)
 return "\n".join([f"UV0 GLB: sprawdzone prymitywy {checked}, bez UV0 {missing}, niepotwierdzone {held}.",f"Pary UV0 {vertices}; NaN/Inf {bad}; poza 0–1 {outside}. Trójkąty o zerowym polu UV: {flat}/{triangles}; nieocenione {unread_tri}.",*rows,"Odczyt BIN: UV0 float lub znormalizowane unsigned byte/short i indeksy TRIANGLES. Poza 0–1 może być celowe przy powtarzaniu tekstury; zerowe pole nie dowodzi widocznego błędu. Nie renderuję, nie oceniam nakładania wysp ani nie zmieniam pliku."])
def run(w,path):
 p=safe_path(w.root,path,{".glb"})
 with p.open("rb") as f:
  f.seek(0,2);size=f.tell()
  def read(off,n):
   f.seek(off);d=f.read(n)
   if len(d)!=n:raise ValueError(BAD)
   return d
  return inspect(read,size)
