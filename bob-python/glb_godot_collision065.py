"""Static concave Godot collision from exact GLB default scene geometry."""
import base64,io,json,math,re,struct,zipfile,zlib,hashlib
from glb_fit062 import parse,CAP
from glb_scene060 import inspect
from glb_preview060 import raster,cross,sub
from program_adapters import safe_path
BAD="Nie przygotowałem kolizji. Wymagam samodzielnego statycznego GLB 2.0 do 6 MiB, do 5000 prawidłowych trójkątów, bez animacji i rozszerzeń. Oryginał bez zmian."
def request(t):
 m=re.fullmatch(r"(?iu)(?:utwórz|utworz|zbuduj|wygeneruj|zrób|zrob)\s+statyczn[ąa]\s+kolizj[ęe]\s+Godot\s+(?:z|dla)\s+GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)[?!]?",t.strip())
 return m[1] if m else None
def build(raw):
 doc,_=parse(raw);n=struct.unpack_from("<I",raw,12)[0]
 def unique(pairs):
  out={}
  for k,v in pairs:
   if k in out:raise ValueError(BAD)
   out[k]=v
  return out
 if n>80000:raise ValueError(BAD)
 json.loads(raw[20:20+n],object_pairs_hook=unique);tris=[];m={};inspect(lambda i,n:raw[i:i+n],len(raw),triangles=tris,metrics=m)
 if not 1<=len(tris)<=5000 or any(abs(v)>1000 for v in m["lo"]+m["hi"]):raise ValueError(BAD)
 data=[]
 for tri in tris:
  pts=[struct.unpack("<3f",struct.pack("<3f",*p)) for p in tri]
  n=cross(sub(pts[1],pts[0]),sub(pts[2],pts[0]))
  if sum(v*v for v in n)<=1e-20:raise ValueError(BAD)
  # Godot shape consumes opposite winding to glTF; double-sided explicitly.
  for p in (pts[0],pts[2],pts[1]):data.extend(p)
 result=('[gd_scene load_steps=2 format=3]\n\n[sub_resource type="ConcavePolygonShape3D" id="ConcavePolygonShape3D_bob"]\nbackface_collision = true\ndata = PackedVector3Array('+', '.join(format(v,'.9g') for v in data)+')\n\n[node name="BobStaticCollision" type="StaticBody3D"]\n\n[node name="CollisionShape3D" type="CollisionShape3D" parent="."]\nshape = SubResource("ConcavePolygonShape3D_bob")\n').encode()
 png=raster(tris,"iso");report={"source_sha256":hashlib.sha256(raw).hexdigest(),"triangles":len(tris),"coordinates":"glTF default scene world-space transformed, float32, Y up, reverse winding","dimensions_m":m["dims"],"min_m":m["lo"],"max_m":m["hi"],"backface_collision":True,"static_only":True,"notes":"Godot 4 ConcavePolygonShape3D in StaticBody3D. No visual mesh, no dynamic body, physics performance unmeasured."}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("collision.tscn",result);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report,allow_nan=False))
 return b.getvalue(),png,report
def answer(r):return f"Utworzyłem statyczną siatkę kolizji do Godot 4: {r['triangles']} trójkątów rzeczywistej geometrii po transformacjach. ZIP zawiera samodzielną scenę collision.tscn (StaticBody3D, ConcavePolygonShape3D), podgląd i raport. Otwory zostają otwarte. Nie używaj jako ruchomej bryły, wydajność fizyki niezmierzona. Oryginał bez zmian."
def handle(chat,path):
 try:
  p=safe_path(chat.s.w.root,path,{".glb"})
  with p.open("rb") as f:raw=f.read(CAP+1)
  archive,png,r=build(raw);return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,OSError,TypeError,KeyError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
