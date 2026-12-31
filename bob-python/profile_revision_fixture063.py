import io,json,zipfile,math
from glb_scene060 import inspect
from glb_lathe_fixture063 import Q as LATHE
from glb_polygon_fixture063 import Q as POLYGON
REV="Zmien wysokosc tej bryly na 80 cm"
REV2="Zmien wysokosc na 30 cm"
BAD="Zmien wysokosc tej bryly na 0 cm"
def read(raw):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None
  g=z.read("model.glb");r=json.loads(z.read("report.json"))
 m={};tri=[];inspect(lambda i,n:g[i:i+n],len(g),triangles=tri,metrics=m)
 return r,m,tri
def verify(a,b,mode):
 r1,m1,t1=read(a);r2,m2,t2=read(b)
 before,after=(.6,.8) if mode=="lathe" else (.2,.3)
 assert math.isclose(m1["dims"][1],before,abs_tol=1e-6) and math.isclose(m2["dims"][1],after,abs_tol=1e-6)
 assert m1["triangles"]==m2["triangles"] and m1["lo"][1]==m2["lo"][1]==0
 for a,b in zip(t1,t2):
  for p,q in zip(a,b):
   assert p[0]==q[0] and p[2]==q[2] and math.isclose(q[1],p[1]*after/before,abs_tol=1e-6)
 if mode=="lathe":
  assert [p[1] for p in r1["profile_m"]]==[p[1] for p in r2["profile_m"]]
 else:assert r1["outline_cm"]==r2["outline_cm"] and r1["area_m2"]==r2["area_m2"]
