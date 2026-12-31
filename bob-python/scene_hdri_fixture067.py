"""Public synthetic HDRI maps (not photos) with directional coloured light; exact portable archive/receipt checks."""
import math,io,json,hashlib,zipfile
from scene_render_fixture066 import FILES as SCENE
from png_alpha056 import decode
Q="Przygotuj render sceny GLB prop.glb z ukosa swiatlo HDRI warm.hdr"
Q2=Q.replace("warm.hdr","cool.hdr")
BAD=Q.replace("warm.hdr","invalid.hdr")
LOAD="Wczytaj zadanie renderu sceny z pliku render.zip"
INVALID=LOAD.replace("render.zip","tampered.zip")
def rgbe(rgb):
 maximum=max(rgb)
 if maximum<=1e-32:return (0,0,0,0)
 m,e=math.frexp(maximum);scale=m*256/maximum
 return tuple(min(255,int(v*scale)) for v in rgb)+(e+128,)
def environment(warm):
 w,h=64,32
 out=bytearray(b"#?RADIANCE\n# Synthetic bounded QA environment\nFORMAT=32-bit_rle_rgbe\n\n"+f"-Y {h} +X {w}\n".encode())
 for y in range(h):
  row=[]
  for x in range(w):
   spot=6*math.exp(-((x-20)**2+(y-8)**2)/35)+2*math.exp(-((x-47)**2+(y-14)**2)/80)
   if warm:rgb=(.35+spot,.22+spot*.52,.12+spot*.20)
   else:rgb=(.12+spot*.20,.22+spot*.52,.35+spot)
   row.append(rgbe(rgb))
  out.extend((2,2,0,w))
  for c in range(4):out.append(w);out.extend(q[c] for q in row)
 return bytes(out)
FILES={"prop.glb":SCENE["prop.glb"],"warm.hdr":environment(True),"cool.hdr":environment(False),"invalid.hdr":environment(True)[:-3]}
def verify_bundle(data,env="warm.hdr"):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","render.json","preview.png","environment.hdr"}
  assert z.read("model.glb")==FILES["prop.glb"] and z.read("environment.hdr")==FILES[env]
  r=json.loads(z.read("render.json"));p=z.read("preview.png")
 assert r=={"version":2,"source_sha256":hashlib.sha256(FILES["prop.glb"]).hexdigest(),"camera":"threequarter","lighting":"hdri","width":512,"height":512,"samples":48,"hdri_sha256":hashlib.sha256(FILES[env]).hexdigest(),"hdri_size":[64,32]} and decode(p)[0]>0
 return r,p
def tamper(data):
 out=io.BytesIO()
 with zipfile.ZipFile(io.BytesIO(data)) as z,zipfile.ZipFile(out,"w") as w:
  for name in z.namelist():w.writestr(name,FILES["cool.hdr"] if name=="environment.hdr" else z.read(name))
 return out.getvalue()
def verify_image(data,recipe,preview):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert z.testzip() is None and set(z.namelist())=={"image.png","report.json"}
  p=z.read("image.png");r=json.loads(z.read("report.json"))
  w,h,c,pixels,*_=decode(p);assert (w,h,c)==(512,512,3) and p!=preview
 assert r["recipe"]==recipe and r["environment_sha256"]==recipe["hdri_sha256"] and r["environment_size"]==recipe["hdri_size"] and r["lighting_actual"]=="HDRI"
 assert r["engine"]=="CYCLES" and r["device"]=="CPU" and r["triangles"]==24 and r["source_sha256"]==recipe["source_sha256"] and r["image_sha256"]==hashlib.sha256(p).hexdigest()
 return r,p
