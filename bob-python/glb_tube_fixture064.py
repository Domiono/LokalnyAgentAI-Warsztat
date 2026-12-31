import io,json,struct,zipfile,math,collections
Q="Zbuduj rure po trasie: 0/0; 100/0; 100/80 cm promien 5 cm scianka 1 cm"
BAD="Zbuduj rure po trasie: 0/0; 100/0; 100/5; 0/5 cm promien 5 cm scianka 1 cm"
def verify(raw):
 from glb_scene060 import inspect
 from glb_preview060 import cross,dot
 from png_alpha056 import decode
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"}
  g=z.read("model.glb");r=json.loads(z.read("report.json"));p=z.read("preview.png")
 assert r["triangles"]==192 and r["open_ends"] and r["length_cm"]==180 and r["radius_cm"]==5 and r["wall_cm"]==1
 m={};tri=[];inspect(lambda i,n:g[i:i+n],len(g),triangles=tri,metrics=m)
 assert m["triangles"]==192 and all(abs(x-y)<1e-6 for x,y in zip(m["dims"],(1.05,.10,.85)))
 edge=collections.Counter();vol=0
 for t in tri:
  pts=[tuple(round(v,6) for v in x) for x in t];assert len(set(pts))==3
  for a,b in zip(pts,pts[1:]+pts[:1]):edge[tuple(sorted((a,b)))]+=1
  vol+=dot(t[0],cross(t[1],t[2]))/6
 expected=.5*16*math.sin(2*math.pi/16)*(.05**2-.04**2)*1.8
 assert set(edge.values())=={2} and abs(vol-expected)<1e-6,(set(edge.values()),vol,expected)
 n=struct.unpack_from("<I",g,12)[0];doc=json.loads(g[20:20+n]);bin=g[28+n:];assert len(bin)==192*3*32
 assert doc["meshes"][0]["primitives"][0]["attributes"]=={"POSITION":0,"NORMAL":1,"TEXCOORD_0":2}
 records=list(struct.iter_unpack("<8f",bin));assert all(abs(math.sqrt(sum(v*v for v in row[3:6]))-1)<1e-6 for row in records)
 assert all(-1e-6<=v<=1.000001 for row in records for v in row[6:])
 # Inner and outer ring points both exist at both open ends, no center vertices.
 start=[v for v in records if abs(v[0])<1e-7];end=[v for v in records if abs(v[2]-.8)<1e-7]
 for rows,center,axis in ((start,(.05,0),(1,2)),(end,(1,.05),(0,1))):
  radii={round(math.hypot(v[axis[0]]-center[0],v[axis[1]]-center[1]),5) for v in rows}
  assert radii=={.04,.05},radii
 assert decode(p)[:2]==(256,256);return m["dims"]
