"""Role-aware PNG downsampling and lossless non-image bufferView compaction."""
import base64,copy,io,json,math,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from glb_scene060 import inspect
from glb_bounds059 import integer
from glb_preview060 import raster
from glb_basecolor060 import LUT,encode
from png_alpha056 import decode
from program_adapters import safe_path
BAD="Nie przygotowałem kopii GLB. Wymagam statycznego samodzielnego GLB 2.0 do 6 MiB, rozłącznych zakresów BIN, osadzonych PNG RGB/RGBA 8-bit do 1 MP oraz jednoznacznego zastosowania map. Oryginał bez zmian."
def request(t):
 m=re.fullmatch(r"(?iu)(?:zmniejsz|zoptymalizuj)\s+(?:osadzone\s+)?tekstury\s+PNG\s+w\s+modelu\s+GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+do\s+(?:maksymalnie\s+)?([0-9]{1,4})\s*px[?!]?",t.strip())
 return (m[1],int(m[2])) if m else None
def get(arr,i):
 row=arr[integer(i)]
 if not isinstance(row,dict):raise ValueError(BAD)
 return row
def roles(doc):
 tex=doc.get("textures",[]);images=doc.get("images",[]);mats=doc.get("materials",[])
 if not all(isinstance(v,list) and len(v)<=100 for v in (tex,images,mats)):raise ValueError(BAD)
 result={i:set() for i in range(len(images))}
 def role(m,key,kind):
  if key not in m:return
  info=m[key]
  if not isinstance(info,dict):raise ValueError(BAD)
  source=integer(get(tex,info["index"])["source"])
  if source not in result:raise ValueError(BAD)
  result[source].add(kind)
 for m in mats:
  if not isinstance(m,dict):raise ValueError(BAD)
  p=m.get("pbrMetallicRoughness",{})
  if not isinstance(p,dict):raise ValueError(BAD)
  role(p,"baseColorTexture","srgb");role(m,"emissiveTexture","srgb")
  role(m,"normalTexture","normal")
  role(p,"metallicRoughnessTexture","linear");role(m,"occlusionTexture","linear")
 return result
def _round(x):return max(0,min(255,math.floor(x+.5)))
def half(w,h,ch,pix,kind):
 W,H=(w+1)//2,(h+1)//2
 out=bytearray(W*H*ch)
 for y in range(H):
  for x in range(W):
   indices=[(sy*w+sx)*ch for sy in range(2*y,min(h,2*y+2)) for sx in range(2*x,min(w,2*x+2))]
   n=len(indices);off=(y*W+x)*ch
   if kind=="srgb":
    weights=[pix[i+3]/255 if ch==4 else 1 for i in indices];total=sum(weights)
    for k in range(3):out[off+k]=encode(sum(LUT[pix[i+k]]*a for i,a in zip(indices,weights))/total) if total>0 else 0
    if ch==4:out[off+3]=_round(255*total/n)
   elif kind=="normal":
    v=[sum((pix[i+k]/255)*2-1 for i in indices)/n for k in range(3)]
    length=math.sqrt(sum(c*c for c in v));v=[c/length for c in v] if length>1e-3 else [0,0,1]
    for k in range(3):out[off+k]=_round((v[k]+1)*127.5)
    if ch==4:out[off+3]=255
   elif kind=="linear":
    for k in range(ch):out[off+k]=_round(sum(pix[i+k] for i in indices)/n)
   else:raise ValueError(BAD)
 return W,H,bytes(out)
def png_rgba_rgb(w,h,pixels,ch):
 if ch not in (3,4) or len(pixels)!=w*h*ch:raise ValueError(BAD)
 def chunk(kind,data):return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
 scan=b"".join(b"\0"+pixels[y*w*ch:(y+1)*w*ch] for y in range(h))
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2 if ch==3 else 6,0,0,0))+chunk(b"IDAT",zlib.compress(scan,6))+chunk(b"IEND",b"")
def reduce_image(raw,limit,kind):
 w,h,ch,pixels,_,counts=decode(raw)
 if ch not in (3,4) or (kind!="srgb" and counts!=(0,0,w*h)):raise ValueError(BAD)
 W,H=w,h
 while max(W,H)>limit:W,H,pixels=half(W,H,ch,pixels,kind)
 if (W,H)==(w,h):return raw,(w,h),(W,H)
 out=png_rgba_rgb(W,H,pixels,ch);a,b,c,check,_,_=decode(out)
 if (a,b,c,check)!=(W,H,ch,pixels):raise ValueError(BAD)
 return out,(w,h),(W,H)
def pack_raw(doc,data):
 js=json.dumps(doc,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4)
 total=28+len(js)+len(data)
 if total>CAP:raise ValueError(BAD)
 return struct.pack("<4sIII4s",b"glTF",2,total,len(js),b"JSON")+js+struct.pack("<I4s",len(data),b"BIN\0")+data
def unique(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError(BAD)
  out[k]=v
 return out
def optimize(raw,limit):
 if not 16<=limit<=1024:raise ValueError(BAD)
 doc,bc=parse(raw)
 n=struct.unpack_from("<I",raw,12)[0]
 if n>80000:raise ValueError(BAD)
 json.loads(raw[20:20+n].decode("utf8"),object_pairs_hook=unique)
 if len(bc)<8 or struct.unpack_from("<I4s",bc)!=(len(bc)-8,b"BIN\0"):raise ValueError(BAD)
 oldbin=bc[8:];bs=integer(doc["buffers"][0]["byteLength"]);views=doc["bufferViews"];images=doc.get("images",[])
 if len(doc["buffers"])!=1 or not 0<=len(oldbin)-bs<=3 or not 1<=len(views)<=3000 or not images:raise ValueError(BAD)
 original=copy.deepcopy(doc);segments=[]
 for i,v in enumerate(views):
  start=integer(v.get("byteOffset",0));length=integer(v["byteLength"])
  if integer(v["buffer"])!=0 or start+length>bs or length<=0:raise ValueError(BAD)
  segments.append((start,start+length,i))
 ordered=sorted(segments)
 if any(a[1]>b[0] for a,b in zip(ordered,ordered[1:])):raise ValueError(BAD)
 accessviews=set()
 for a in doc["accessors"]:
  if "sparse" in a:raise ValueError(BAD)
  if "bufferView" in a:accessviews.add(integer(a["bufferView"]))
 imageviews=set();mods={};rows=[];before=after=0;skips=0
 usage=roles(doc);shared={}
 for i,img in enumerate(images):
  if not isinstance(img,dict) or "uri" in img:raise ValueError(BAD)
  v=integer(img["bufferView"]);mime=img.get("mimeType")
  if v in shared and shared[v][0]!=mime:raise ValueError(BAD)
  shared.setdefault(v,(mime,set()))[1].update(usage[i])
 for i,img in enumerate(images):
  if not isinstance(img,dict) or "uri" in img:raise ValueError(BAD)
  v=integer(img["bufferView"])
  if v>=len(views) or v in accessviews or "byteStride" in views[v] or "target" in views[v]:raise ValueError(BAD)
  if v in imageviews:continue
  imageviews.add(v);start,end,_=segments[v];kinds=shared[v][1]
  if img.get("mimeType")!="image/png" or not kinds:
   skips+=1;continue
  if len(kinds)!=1:raise ValueError(BAD)
  kind=next(iter(kinds));blob,old,new=reduce_image(oldbin[start:end],limit,kind)
  before+=old[0]*old[1]*4;after+=new[0]*new[1]*4
  rows.append({"image":i,"role":kind,"old_size":old,"new_size":new})
  if old!=new:mods[v]=blob
 if not mods:raise ValueError("Żadna obsługiwana mapa PNG nie wymaga zmniejszenia. Nie utworzyłem kopii.")
 data=bytearray()
 for i,(start,end,_) in enumerate(segments):
  data.extend(b"\0"*((-len(data))%4));v=views[i];blob=mods.get(i,oldbin[start:end]);v["byteOffset"]=len(data);v["byteLength"]=len(blob);data.extend(blob)
 data.extend(b"\0"*((-len(data))%4));doc["buffers"][0]["byteLength"]=len(data)
 out=pack_raw(doc,data)
 verified,vbc=parse(out);newbin=vbc[8:]
 for i,(start,end,_) in enumerate(segments):
  view=verified["bufferViews"][i];a=view["byteOffset"];b=a+view["byteLength"]
  if newbin[a:b]!=mods.get(i,oldbin[start:end]):raise ValueError(BAD)
 for k in ("accessors","meshes","nodes","scenes","materials","textures","images"):
  if verified.get(k)!=original.get(k):raise ValueError(BAD)
 old={};new={};tris=[]
 inspect(lambda i,n:raw[i:i+n],len(raw),metrics=old)
 inspect(lambda i,n:out[i:i+n],len(out),triangles=tris,metrics=new)
 if any(old[k]!=new[k] for k in ("dims","lo","hi","triangles","positions","instances","primitives")):raise ValueError(BAD)
 surfaces=[];colored=[]
 try:
  inspect(lambda i,n:out[i:i+n],len(out),triangles=colored,surfaces=surfaces)
  png=raster(colored,"iso",surfaces);preview="basecolor_uv0"
 except (ValueError,TypeError,KeyError,IndexError,struct.error,zlib.error):
  png=raster(tris,"iso");preview="geometry_only"
 report={"resized":len(mods),"png_rgba8_before":before,"png_rgba8_after":after,"file_before":len(raw),"file_after":len(out),"skipped_other_or_unreferenced":skips,"maps":rows,"triangles":new["triangles"],"dimensions_m":new["dims"],"preview":preview,"filter":"2x2 mip-like halves, sRGB premultiplied alpha, linear ORM, renormalized normals; not GPU measurement"}
 return out,png,report
def answer(r):
 return f"Zmniejszyłem {r['resized']} osadzonych map PNG. Szacunek RGBA8 sprawdzonych map: {r['png_rgba8_before']} → {r['png_rgba8_after']} B; plik GLB {r['file_before']} → {r['file_after']} B. Zachowana geometria i wszystkie odwołania materiałów. Pominięte inne formaty lub nieużywane obrazy: {r['skipped_other_or_unreferenced']}. Nie mierzyłem RAM/GPU ani pełnego PBR. Oryginał bez zmian."
def handle(chat,cmd):
 try:
  path,limit=cmd;p=safe_path(chat.s.w.root,path,{".glb"})
  with p.open("rb") as f:raw=f.read(CAP+1)
  out,png,r=optimize(raw,limit)
  data=io.BytesIO()
  with zipfile.ZipFile(data,"w",zipfile.ZIP_DEFLATED) as z:
   z.writestr("model.glb",out);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
  return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(data.getvalue()).decode())
 except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError) as e:
  return chat.result(str(e) if str(e).startswith("Żadna obsługiwana") else BAD)
