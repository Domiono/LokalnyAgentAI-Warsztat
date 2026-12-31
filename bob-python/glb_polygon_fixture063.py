import io,json,struct,zipfile,math,collections
Q="Wytlocz obrys: 0/0; 100/0; 100/40; 40/40; 40/100; 0/100 cm wysokosc 20 cm"
BAD="Wytlocz obrys: 0/0; 100/100; 0/100; 100/0 cm wysokosc 20 cm"
def verify(raw):
 from glb_scene060 import inspect
 from png_alpha056 import decode
 from glb_preview060 import cross,dot
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"}
  g=z.read("model.glb");r=json.loads(z.read("report.json"));p=z.read("preview.png")
 assert r["triangles"]==20 and r["solid_capped"] and r["min_y_m"]==0 and r["height_cm"]==20 and abs(r["area_m2"]-.64)<1e-8
 m={};tri=[];inspect(lambda i,n:g[i:i+n],len(g),triangles=tri,metrics=m)
 assert m["triangles"]==20 and all(abs(x-y)<1e-6 for x,y in zip(m["dims"],(1,.2,1)))
 edges=collections.Counter();vol=0
 for t in tri:
  pts=[tuple(round(v,6) for v in x) for x in t]
  assert len(set(pts))==3
  for a,b in zip(pts,pts[1:]+pts[:1]):edges[tuple(sorted((a,b)))]+=1
  vol+=dot(t[0],cross(t[1],t[2]))/6
 assert set(edges.values())=={2} and abs(vol-.128)<1e-6,(edges,vol)
 n=struct.unpack_from("<I",g,12)[0];doc=json.loads(g[20:20+n]);bin=g[28+n:];assert len(bin)==20*3*32
 assert doc["meshes"][0]["primitives"][0]["attributes"]=={"POSITION":0,"NORMAL":1,"TEXCOORD_0":2}
 records=list(struct.iter_unpack("<8f",bin));assert all(abs(math.sqrt(sum(v*v for v in row[3:6]))-1)<1e-6 for row in records)
 assert all(-1e-6<=v<=1.000001 for row in records for v in row[6:])
 assert decode(p)[:2]==(256,256)
 return m["dims"]
