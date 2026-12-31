import io,json,struct,zipfile,math,collections
Q="Utworz bryle obrotowa: 0/20; 10/20; 40/8; 60/12 cm"
BAD="Utworz bryle obrotowa: 10/20; 0/10 cm"
def verify(raw):
 from glb_scene060 import inspect
 from png_alpha056 import decode
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"}
  g=z.read("model.glb");r=json.loads(z.read("report.json"));p=z.read("preview.png")
 assert r["triangles"]==256 and r["sectors"]==32 and r["solid_capped"] and r["min_y_m"]==0 and r["profile_m"]==[[0,.2],[.1,.2],[.4,.08],[.6,.12]]
 m={};tri=[];inspect(lambda i,n:g[i:i+n],len(g),triangles=tri,metrics=m)
 assert m["triangles"]==256 and all(abs(x-y)<1e-6 for x,y in zip(m["dims"],(.4,.6,.4)))
 edges=collections.Counter()
 for t in tri:
  pts=[tuple(round(v,6) for v in x) for x in t]
  assert len(set(pts))==3
  for a,b in zip(pts,pts[1:]+pts[:1]):edges[tuple(sorted((a,b)))]+=1
 assert set(edges.values())=={2},collections.Counter(edges.values())
 n=struct.unpack_from("<I",g,12)[0];doc=json.loads(g[20:20+n]);bin=g[28+n:];assert len(bin)==256*3*32
 assert doc["meshes"][0]["primitives"][0]["attributes"]=={"POSITION":0,"NORMAL":1,"TEXCOORD_0":2}
 records=list(struct.iter_unpack("<8f",bin));assert all(abs(math.sqrt(sum(v*v for v in row[3:6]))-1)<1e-6 for row in records)
 assert all(-1e-6<=v<=1.000001 for row in records for v in row[6:])
 assert decode(p)[:2]==(256,256)
 return m["dims"]
