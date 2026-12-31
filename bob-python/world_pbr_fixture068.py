"""One real shared mesh/material, parent transform, local three-map texture placement."""
import io,json,struct,hashlib,zipfile,math
from material_jobs import png_bytes
from glb_index_exact065 import pack_raw
from glb_pbr_bind_fixture065 import parse
Q="Nałóż kolor kolor.png normal normal.png ORM orm.png na część panel w modelu scena.glb i powtarzaj co 25 cm"
Q2="Przypisz mapy materiału kolor kolor.png normal normal.png ORM orm.png na element drugi w modelu scena.glb powtórzenie co 40 cm"
BAD=Q.replace("część","część").replace("część panel","część brak")
SHEAR=Q.replace("scena.glb","skos.glb")
def make(shear=False):
 # 1×1 XY local plane, indexed shared primitive. Parent scales 2× and 1.5× for selected panel.
 pos=[(0,0,0),(1,0,0),(1,1,0),(0,1,0)]
 uv=[(0,0),(1,0),(1.2 if shear else 1,1),(0,1)]
 data=bytearray()
 for p,t in zip(pos,uv):data.extend(struct.pack("<8f",*p,0,0,1,*t))
 off=len(data);data.extend(struct.pack("<6H",0,1,2,0,2,3))
 doc={"asset":{"version":"2.0"},"scene":0,"scenes":[{"nodes":[0,2]}],"nodes":[{"name":"parent","scale":[2,1.5,1],"children":[1]},{"name":"panel","mesh":0},{"name":"drugi","mesh":0,"translation":[2.3,.25,0]}],"meshes":[{"name":"shared","primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"indices":3,"material":0,"mode":4}]}],"materials":[{"name":"szary","pbrMetallicRoughness":{"baseColorFactor":[.35,.35,.35,1],"roughnessFactor":.7,"metallicFactor":0}}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":off,"byteStride":32,"target":34962},{"buffer":0,"byteOffset":off,"byteLength":12,"target":34963}],"accessors":[{"bufferView":0,"byteOffset":0,"componentType":5126,"count":4,"type":"VEC3","min":[0,0,0],"max":[1,1,0]},{"bufferView":0,"byteOffset":12,"componentType":5126,"count":4,"type":"VEC3"},{"bufferView":0,"byteOffset":24,"componentType":5126,"count":4,"type":"VEC2"},{"bufferView":1,"componentType":5123,"count":6,"type":"SCALAR"}],"buffers":[{"byteLength":len(data)}]}
 return pack_raw(doc,data)
def fixtures():
 size=16;col=bytearray();nom=bytearray();orm=bytearray()
 for y in range(size):
  for x in range(size):
   a=(x//4+y//4)%2;col.extend((175,78,26) if a else (42,132,174))
   nom.extend((140 if x%4<2 else 116,135 if y%4<2 else 121,254));orm.extend((255,65 if a else 170,30))
 return {"scena.glb":make(),"skos.glb":make(True),"kolor.png":png_bytes(size,size,col,3),"normal.png":png_bytes(size,size,nom,3),"orm.png":png_bytes(size,size,orm,3)}
CASES=[("panel",Q,True),("drugi",Q2,True),("absent",BAD,False),("shear",SHEAR,False)]
def verify(archive,name,source=None):
 from glb_scene060 import inspect
 from png_alpha056 import decode
 from scene_render066 import imported
 source=fixtures() if source is None else source
 old,original=parse(source["scena.glb"])
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","render.json"} and z.testzip() is None
  out=z.read("model.glb");doc,data=parse(out);preview=z.read("preview.png")
 assert imported(archive)[0]==out
 assert data[:len(original)]==original
 for k in ("accessors","meshes","materials","bufferViews"):assert doc[k][:len(old[k])]==old[k]
 target=1 if name=="panel" else 2;other=2 if target==1 else 1
 assert doc["nodes"][other]==old["nodes"][other] and doc["nodes"][0]==old["nodes"][0] and doc["nodes"][target]["mesh"]!=old["nodes"][target]["mesh"]
 p=doc["meshes"][doc["nodes"][target]["mesh"]]["primitives"][0];o=old["meshes"][0]["primitives"][0]
 assert p["attributes"]["POSITION"]==o["attributes"]["POSITION"] and p["attributes"]["NORMAL"]==o["attributes"]["NORMAL"] and p["indices"]==o["indices"]
 mat=doc["materials"][p["material"]];pbr=mat["pbrMetallicRoughness"];ids=[pbr["baseColorTexture"]["index"],mat["normalTexture"]["index"],pbr["metallicRoughnessTexture"]["index"]]
 assert mat["occlusionTexture"]["index"]==ids[2]
 for file,i in zip(("kolor.png","normal.png","orm.png"),ids):
  im=doc["images"][doc["textures"][i]["source"]];view=doc["bufferViews"][im["bufferView"]];start=view["byteOffset"];assert data[start:start+view["byteLength"]]==source[file]
 a=doc["accessors"][p["attributes"]["TEXCOORD_0"]];v=doc["bufferViews"][a["bufferView"]];off=v["byteOffset"];uv=list(struct.iter_unpack("<2f",data[off:off+v["byteLength"]]))
 U,V=(8,6) if name=="panel" else (2.5,2.5);assert uv==[(0,0),(U,0),(U,V),(0,V)],uv
 report=doc["extras"]["bob_world_pbr068"];period=.25 if name=="panel" else .4
 assert report["node"]==name and report["node_index"]==target and math.isclose(report["texture_period_m"],period)
 assert all(abs(n-period)<1e-6 for n in report["verified_m_per_uv"]) and report["source_sha256"]==hashlib.sha256(source["scena.glb"]).hexdigest()
 assert report["map_sha256"]==[hashlib.sha256(source[f]).hexdigest() for f in ("kolor.png","normal.png","orm.png")]
 a=[];b=[];inspect(lambda i,n:source["scena.glb"][i:i+n],len(source["scena.glb"]),triangles=a);inspect(lambda i,n:out[i:i+n],len(out),triangles=b);assert a==b
 w,h,ch,pix,_,counts=decode(preview)
 # Native Android Bitmap PNG is RGBA while desktop raster is RGB. Compare
 # the actual RGB channels, require all alpha opaque, never ignore transparency.
 assert (w,h)==(256,256) and ch in (3,4) and counts==(0,0,w*h),(w,h,ch,counts)
 rgb=bytes(v for i in range(0,len(pix),ch) for v in pix[i:i+3])
 # Independently re-render the actual exported GLB, not source or recipe.
 # One quantization step permits Java Math.round vs Python round, but not a
 # different material, tile placement, lost pixels or visible transparency.
 from glb_preview060 import raster
 tris=[];surfaces=[];inspect(lambda i,n:out[i:i+n],len(out),triangles=tris,surfaces=surfaces)
 rw,rh,rc,reference,_,_=decode(raster(tris,"iso",surfaces))
 assert (rw,rh,rc)==(w,h,3) and len(reference)==len(rgb)
 errors=[abs(a-b) for a,b in zip(rgb,reference)]
 assert max(errors)<=1,(max(errors),sum(x!=0 for x in errors))
 # Actual exported UV preview contains both colors and original gray sibling.
 colors=[tuple(rgb[i:i+3]) for i in range(0,len(rgb),3)]
 assert sum(1 for r,g,b in colors if r>2*b and r>1.5*g)>100 and sum(1 for r,g,b in colors if b>2*r and g>r)>100
 return report
def verify_render(raw,bundle):
 from png_alpha056 import decode
 from scene_render066 import imported
 model,recipe=imported(bundle)
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert set(z.namelist())=={"image.png","report.json"};p=z.read("image.png");r=json.loads(z.read("report.json"))
 assert r["engine"]=="CYCLES" and r["device"]=="CPU" and r["recipe"]==recipe and r["source_sha256"]==hashlib.sha256(model).hexdigest() and r["image_sha256"]==hashlib.sha256(p).hexdigest()
 assert r["triangles"]==4 and r["asset_images"]==3
 w,h,ch,data,*_=decode(p);assert (w,h)==(512,512) and ch in (3,4)
 pixels=[data[i:i+3] for i in range(0,len(data),ch)]
 red=sum(1 for r,g,b in pixels if r>g*1.35 and r>b*1.6);blue=sum(1 for r,g,b in pixels if b>r*1.35 and g>r*1.2)
 assert red>200 and blue>200,(red,blue)
 return {"red_pixels":red,"blue_pixels":blue,"sha":r["image_sha256"]}
