"""Actual aperture geometry, material bytes and analytic loss independently checked."""
import hashlib,io,json,math,struct,zipfile,collections
from glb_texture_reduce_fixture065 import parse
from union_model_fixture069 import TABLE,BLOCK,DISCONNECTED,MIXED
from png_alpha056 import decode
CUT="Wytnij w blacie prostokątny otwór 20x10 cm na środku, przez całą grubość"
OFFSET="Wytnij w części most prostokątny otwór 12x10 cm 8 cm w prawo od środka, przez całą grubość"
LARGE=CUT.replace("20x10","119x58")
SUPPORT=CUT.replace("20x10","110x50")
UNKNOWN=CUT.replace("blacie","nieznanej")
def verify(before,after,case):
 with zipfile.ZipFile(io.BytesIO(before)) as z:a,ab=parse(z.read("model.glb"))
 with zipfile.ZipFile(io.BytesIO(after)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","report.json","preview.png"};raw=z.read("model.glb");b,bb=parse(raw);report=json.loads(z.read("report.json"));assert decode(z.read("preview.png"))[0]>0
 assert len(a["nodes"])==(5 if case=="center" else 4) and len(b["nodes"])==1
 assert a["materials"][0]["pbrMetallicRoughness"]==b["materials"][0]["pbrMetallicRoughness"]
 if "images" in a:
  def image(d,p):
   v=d["bufferViews"][d["images"][0]["bufferView"]];return p[v["byteOffset"]:v["byteOffset"]+v["byteLength"]]
  assert image(a,ab)==image(b,bb) and hashlib.sha256(image(b,bb)).hexdigest()==report["texture_sha256"]
 else:assert "images" not in b
 count=b["accessors"][0]["count"];area=vol=0;edges=collections.Counter();vs=[]
 for i in range(0,count,3):
  xyz=[struct.unpack_from("<3f",bb,(i+j)*32) for j in range(3)];vs+=xyz;v,w,p=xyz;ab1=[b-a for a,b in zip(v,w)];ac=[b-a for a,b in zip(v,p)];cross=(ab1[1]*ac[2]-ab1[2]*ac[1],ab1[2]*ac[0]-ab1[0]*ac[2],ab1[0]*ac[1]-ab1[1]*ac[0]);area+=math.sqrt(sum(x*x for x in cross))/2
  vol+=(v[0]*(w[1]*p[2]-w[2]*p[1])+v[1]*(w[2]*p[0]-w[0]*p[2])+v[2]*(w[0]*p[1]-w[1]*p[0]))/6
  for x,y in zip(xyz,xyz[1:]+xyz[:1]):edges[x,y]+=1
 assert all(n==1 and edges[y,x]==1 for (x,y),n in edges.items())
 if case=="center":expected=.039024;surf=2.2656;w,d,h=.20,.10,.04;target="blat";center=[0,0]
 else:expected=.056;surf=1.6;w,d,h=.12,.10,.05;target="most";center=[.18,.20]
 assert math.isclose(vol,expected-w*d*h,rel_tol=1e-6) and math.isclose(area,surf-2*w*d+2*(w+d)*h,rel_tol=1e-6)
 # Four new inner wall strips span exact hole limits and thickness, and no
 # triangles in top/bottom planes cover center (independent 2D triangle test).
 cut=report["cut"];assert cut["target"]==target and cut["through"] and abs(cut["removed_volume_m3"]-w*d*h)<1e-8 and all(abs(x-y)<1e-8 for x,y in zip(cut["center_m"],center))
 cx,cz=center[0],-center[1];top=.75 if case=="center" else .4;bottom=top-h
 def inside(x,z,a,b,c):
  def f(p,q):return (x-q[0])*(p[2]-q[2])-(p[0]-q[0])*(z-q[2])
  signs=[f(a,b),f(b,c),f(c,a)];return not(any(v<-1e-8 for v in signs) and any(v>1e-8 for v in signs))
 for i in range(0,len(vs),3):
  tri=vs[i:i+3]
  if all(abs(p[1]-top)<1e-6 for p in tri) or all(abs(p[1]-bottom)<1e-6 for p in tri):assert not inside(cx,cz,*tri)
 assert all(any(abs(v[k]-edge)<1e-6 and bottom-1e-6<=v[1]<=top+1e-6 for v in vs) for k,edge in ((0,cx-w/2),(0,cx+w/2),(2,cz-d/2),(2,cz+d/2)))
 return {"volume":vol,"area":area,"triangles":count//3,"artifact_sha256":hashlib.sha256(after).hexdigest()}
