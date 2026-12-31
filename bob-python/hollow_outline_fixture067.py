"""Independent mesh topology/through-hole proof, one convex and one concave annulus."""
import io,json,struct,zipfile,collections,math
from glb_pbr_bind_fixture065 import parse
Q="Wytlocz obrys z otworem: 0/0; 80/0; 100/40; 80/80; 0/80; -20/40 cm otwor: 15/15; 65/15; 80/40; 65/65; 15/65; 0/40 cm wysokosc 5 cm"
Q2="Wytlocz obrys z otworem: 0/0; 80/0; 80/30; 50/50; 80/80; 0/80 cm otwor: 10/10; 65/10; 65/25; 35/50; 65/70; 10/70 cm wysokosc 4 cm"
BAD=Q.replace("15/15","-30/15")
BAD2=Q2.replace("65/25; 35/50","35/50; 65/25")
def verify(archive,which=1):
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"}
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  doc,bin=parse(z.read("model.glb"));r=json.loads(z.read("report.json"))
 p=doc["meshes"][0]["primitives"][0];a=doc["accessors"][p["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]];start=v.get("byteOffset",0)+a.get("byteOffset",0)
 values=[struct.unpack_from("<8f",bin,start+i*v["byteStride"]) for i in range(a["count"])]
 pts=[x[:3] for x in values];vertices=set(pts);edges=collections.Counter();vol=0
 def orient(a,b,c):return (b[0]-a[0])*(c[2]-a[2])-(b[2]-a[2])*(c[0]-a[0])
 # A vertical ray through an interior point of the intended opening cannot
 # intersect any top/bottom triangle. A sample in the frame must intersect 2.
 tests=((.4,0,.4),(.05,0,.05)) if which==1 else ((.2,0,.4),(.02,0,.02))
 hits=[0,0]
 for i in range(0,len(pts),3):
  a,b,c=pts[i:i+3];vol+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
  if abs(a[1]-b[1])<1e-8 and abs(a[1]-c[1])<1e-8:
   for j,q in enumerate(tests):
    d=[orient(a,b,q),orient(b,c,q),orient(c,a,q)]
    if min(d)>=-1e-9 or max(d)<=1e-9:hits[j]+=1
 assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
 assert len(vertices)-len(edges)//2+len(pts)//3==0 # genus one, closed connected frame
 assert hits[0]==0 and hits[1]>=2
 assert len(pts)//3==r["triangles"]==48 and len(edges)//2==r["edge_pairs"]==72
 assert r["through_hole"] and r["closed_geometric_edge_manifold"]
 expected=(.02375,.325,1.2,.05,.8) if which==1 else (.0121,.2625,.8,.04,.8)
 assert abs(vol-expected[0])<1e-7 and abs(r["volume_m3"]-vol)<1e-7 and abs(r["hole_area_m2"]-expected[1])<1e-8
 assert all(abs(a-b)<1e-6 for a,b in zip(r["dimensions_m"],expected[2:]))
 assert all(abs(sum(x*x for x in v[3:6])-1)<1e-5 and all(0<=x<=1 for x in v[6:]) for v in values)
 return r
