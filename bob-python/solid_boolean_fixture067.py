"""Independent output mesh/volume fixtures for exact 3-axis boolean body."""
import io,json,struct,math,collections,zipfile
from glb_pbr_bind_fixture065 import parse
Q="Zrob bryle 3D 80x60x30 cm. Wytnij wneke 20x20x10 cm od 30/20/20 cm. Wytnij otwor 10x60x10 cm od 5/0/10 cm. Dodaj bryle 30x20x10 cm od 70/20/0 cm."
Q2="Zbuduj model 3D bryly o wymiarach 40x40x10 cm. Dodaj bryle 20x20x40 cm od 10/10/10 cm. Wytnij otwor 10x20x10 cm od 15/10/30 cm. Dodaj bryle 10x20x15 cm od -10/10/0 cm. Wytnij wneke 5x10x5 cm od 12/15/45 cm."
BAD="Zrob bryle 3D 40x40x40 cm. Wytnij wneke 10x10x10 cm od 10/10/10 cm."
BAD2="Zrob bryle 3D 40x40x40 cm. Dodaj bryle 20x20x20 cm od 40/40/0 cm."
BAD3="Zrob bryle 3D 40x40x40 cm. Wytnij wneke 10x10x10 cm od 70/70/70 cm."
def verify(blob,which):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"}
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  raw=z.read("model.glb");d,b=parse(raw);r=json.loads(z.read("report.json"))
 p=d["meshes"][0]["primitives"][0];a=d["accessors"][p["attributes"]["POSITION"]];v=d["bufferViews"][a["bufferView"]];start=v.get("byteOffset",0)+a.get("byteOffset",0)
 pts=[struct.unpack_from("<3f",b,start+i*v["byteStride"]) for i in range(a["count"])]
 normals=[struct.unpack_from("<3f",b,start+i*32+12) for i in range(a["count"])]
 uv=[struct.unpack_from("<2f",b,start+i*32+24) for i in range(a["count"])]
 assert len(d["nodes"])==1 and all(abs(sum(x*x for x in n)-1)<1e-6 for n in normals) and all(0<=x<=1 for t in uv for x in t)
 faces=list(zip(pts[::3],pts[1::3],pts[2::3]));edges=collections.Counter();vol=0
 for a,c,e in faces:
  for x,y in ((a,c),(c,e),(e,a)):edges[tuple(sorted((x,y)))]+=1
  vol+=(a[0]*(c[1]*e[2]-c[2]*e[1])+a[1]*(c[2]*e[0]-c[0]*e[2])+a[2]*(c[0]*e[1]-c[1]*e[0]))/6
 assert all(n==2 for n in edges.values()) and len(faces)==r["triangles"] and abs(vol-r["volume_m3"])<1e-8
 expected,dims=(.138,(1,.3,.6)) if which==1 else (.03275,(.5,.5,.4))
 assert abs(vol-expected)<1e-7 and all(abs(max(p[k] for p in pts)-min(p[k] for p in pts)-dims[k])<1e-6 for k in range(3))
 assert r["edge_manifold"] and r["vertex_manifold"] and r["connected_solid"] and r["no_enclosed_empty_region"]
 return raw,r
