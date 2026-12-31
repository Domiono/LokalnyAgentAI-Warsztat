"""Synthetic texture fixture with independent GLB and pixel preservation checks."""
import io,json,struct,zipfile,zlib,math
from sketch_glb060 import build
from png_alpha056 import decode
Q="Zmniejsz tekstury PNG w modelu GLB prop.glb do 16 px"
BAD="Zmniejsz tekstury PNG w modelu GLB mixed.glb do 16 px"
def png(w,h,p,ch=3):
 def chunk(k,data):return struct.pack(">I",len(data))+k+data+struct.pack(">I",zlib.crc32(k+data)&0xffffffff)
 scan=b"".join(b"\0"+p[y*w*ch:(y+1)*w*ch] for y in range(h))
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2 if ch==3 else 6,0,0,0))+chunk(b"IDAT",zlib.compress(scan))+chunk(b"IEND",b"")
def parse(raw):
 magic,v,l,n,t=struct.unpack_from("<4sIII4s",raw);assert (magic,v,l,t)==(b"glTF",2,len(raw),b"JSON")
 d=json.loads(raw[20:20+n]);size,k=struct.unpack_from("<I4s",raw,20+n);assert k==b"BIN\0" and size==len(raw)-28-n
 return d,raw[28+n:]
def pack(d,b):
 b+=b"\0"*((-len(b))%4);d["buffers"][0]["byteLength"]=len(b)
 j=json.dumps(d,separators=(",",":")).encode();j+=b" "*((-len(j))%4)
 return struct.pack("<4sIII4s",b"glTF",2,28+len(j)+len(b),len(j),b"JSON")+j+struct.pack("<I4s",len(b),b"BIN\0")+b
def fixtures():
 mats=[{"id":"paint","color":[1.,1.,1.],"roughness":1.,"metallic":1.,"texture":"solid"}]
 p=[{"name":"block","shape":"box","position":[0.,0.,.2],"size":[.6,.4,.4],"rotation":[0.,0.,0.],"material":"paint","bevel":0.}]
 doc,data=parse(build({"name":"prop","materials":mats,"parts":p}))
 def checker(a,b):return bytes(v for y in range(32) for x in range(32) for v in (a if (x+y)%2 else b))
 images=[png(32,32,checker((0,0,0),(255,255,255))),png(32,32,checker((255,128,128),(128,128,255))),png(32,32,checker((0,64,128),(255,128,64)))]
 doc["images"]=[];doc["textures"]=[]
 for i,raw in enumerate(images):
  data+=b"\0"*((-len(data))%4);v=len(doc["bufferViews"])
  doc["bufferViews"].append({"buffer":0,"byteOffset":len(data),"byteLength":len(raw)});data+=raw
  doc["images"].append({"bufferView":v,"mimeType":"image/png"});doc["textures"].append({"source":i})
 q=doc["materials"][0];p=q["pbrMetallicRoughness"];p["baseColorTexture"]={"index":0};p["metallicRoughnessTexture"]={"index":2};q["normalTexture"]={"index":1};q["occlusionTexture"]={"index":2}
 prop=pack(doc,data)
 # Ambiguous color/linear reuse is deliberately held, not guessed.
 p["baseColorTexture"]={"index":2};mixed=pack(doc,data)
 return {"prop.glb":prop,"mixed.glb":mixed}
def verify(archive,raw=None):
 raw=fixtures()["prop.glb"] if raw is None else raw
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","report.json"} and z.testzip() is None
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  report=json.loads(z.read("report.json"));old,ob=parse(raw);new,nb=parse(z.read("model.glb"))
  assert report["file_before"]==len(raw) and report["file_after"]==len(z.read("model.glb"))
 for k in ("accessors","meshes","nodes","scenes","materials","textures","images"):assert old[k]==new[k],k
 imageviews=[im["bufferView"] for im in old["images"]]
 for i,v in enumerate(old["bufferViews"]):
  if i not in imageviews:
   a=v.get("byteOffset",0);b=new["bufferViews"][i].get("byteOffset",0);n=v["byteLength"]
   assert new["bufferViews"][i]["byteLength"]==n and ob[a:a+n]==nb[b:b+n]
 for role,v in enumerate(imageviews):
  view=new["bufferViews"][v];start=view["byteOffset"];length=view["byteLength"];w,h,ch,pix,_,_=decode(nb[start:start+length])
  assert (w,h,ch)==(16,16,3)
  unique=set(tuple(pix[j:j+3]) for j in range(0,len(pix),3));assert len(unique)==1
  val=next(iter(unique))
  if role==0:assert val==(188,188,188),val # gamma-aware 50% blend, not 128
  elif role==1:
   assert all(abs(a-b)<=1 for a,b in zip(val,(218,128,218))),val
   v=[x/255*2-1 for x in val];assert abs(math.sqrt(sum(x*x for x in v))-1)<.015
  else:assert val==(128,96,96),val
 assert report["resized"]==3 and report["png_rgba8_before"]==3*32*32*4 and report["png_rgba8_after"]==3*16*16*4
 assert report["triangles"]==12 and report["skipped_other_or_unreferenced"]==0 and report["preview"]=="basecolor_uv0"
 return report
