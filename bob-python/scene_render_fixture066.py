"""Public synthetic textured GLB and portable job/output verification."""
import io,json,hashlib,zipfile
from glb_grid_instances_fixture065 import fixture
from png_alpha056 import decode
Q="Przygotuj render sceny GLB prop.glb z ukosa swiatlo studyjne"
LOAD="Wczytaj zadanie renderu sceny z pliku render.zip"
BAD="Przygotuj render sceny GLB invalid.glb z ukosa swiatlo studyjne"
INVALID=LOAD.replace("render.zip","invalid.zip")
FILES={"prop.glb":fixture(),"invalid.glb":b"invalid GLB"}
def verify_bundle(data,expected=None):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert set(z.namelist())=={"model.glb","render.json","preview.png"} and z.testzip() is None
  model=z.read("model.glb");r=json.loads(z.read("render.json"));p=z.read("preview.png")
  if expected is not None:assert model==expected
  assert r=={"version":1,"source_sha256":hashlib.sha256(model).hexdigest(),"camera":"threequarter","lighting":"studio","width":512,"height":512,"samples":48}
  assert decode(p)[0]>0
 return r,p,model
def verify_image(data,recipe,preview):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert set(z.namelist())=={"image.png","report.json"} and z.testzip() is None
  p=z.read("image.png");r=json.loads(z.read("report.json"))
  w,h,c,pixels,*_=decode(p);assert (w,h,c)==(512,512,3)
  assert len(set(pixels[::3]))>20 and p!=preview
  assert r["recipe"]==recipe and r["source_sha256"]==recipe["source_sha256"] and r["image_sha256"]==hashlib.sha256(p).hexdigest()
  assert r["engine"]=="CYCLES" and r["device"]=="CPU" and r["triangles"]==24 and r["asset_images"]>=1
  frame=r["subject_frame_bounds"];assert min(frame[:2])>=.05 and max(frame[2:])<=.95 and max(frame[2]-frame[0],frame[3]-frame[1])>=.4
 return r,p
def tamper(data):
 out=io.BytesIO()
 with zipfile.ZipFile(io.BytesIO(data)) as z,zipfile.ZipFile(out,"w") as w:
  for name in z.namelist():
   if name=="render.json":r=json.loads(z.read(name));r["source_sha256"]="0"*64;w.writestr(name,json.dumps(r))
   else:w.writestr(name,z.read(name))
 return out.getvalue()
