import io,json,struct,zipfile,math,collections
Q="Utworz naczynie obrotowe: 0/20; 20/25; 40/15 cm scianka 2 cm"
BAD="Utworz naczynie obrotowe: 0/5; 10/3 cm scianka 4 cm"
def verify(raw):
 from glb_scene060 import inspect
 from png_alpha056 import decode
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"}
  g=z.read("model.glb");r=json.loads(z.read("report.json"));p=z.read("preview.png")
 assert r["triangles"]==384 and r["sectors"]==32 and r["open_mouth"] and not r["solid_capped"] and r["min_y_m"]==0 and r["profile_m"]==[[0,.2],[.2,.25],[.4,.15]]
 assert r["radial_wall_m"]==r["bottom_m"]==.02
 m={};tri=[];inspect(lambda i,n:g[i:i+n],len(g),triangles=tri,metrics=m)
 assert m["triangles"]==384 and all(abs(x-y)<1e-6 for x,y in zip(m["dims"],(.5,.4,.5)))
 edges=collections.Counter();directed=collections.Counter();volume=0
 for t in tri:
  pts=[tuple(round(v,6) for v in x) for x in t];a,b,c=t
  assert len(set(pts))==3
  for x,y in zip(pts,pts[1:]+pts[:1]):edges[tuple(sorted((x,y)))]+=1;directed[x,y]+=1
  volume+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
  if all(abs(row[1]-.4)<1e-6 for row in t):assert all(math.hypot(row[0],row[2])>=.13-1e-6 for row in t)
 assert set(edges.values())=={2} and all(v==directed[b,a] for (a,b),v in directed.items())
 def vol(profile):return 16*math.sin(2*math.pi/32)*sum((b[0]-a[0])*(a[1]**2+a[1]*b[1]+b[1]**2)/3 for a,b in zip(profile,profile[1:]))
 expected=vol(r["profile_m"])-vol(r["inner_profile_m"])
 assert expected>0 and abs(volume-expected)<1e-7,(volume,expected)
 assert any(all(abs(row[1]-.02)<1e-6 for row in t) and any(math.hypot(row[0],row[2])<1e-6 for row in t) for t in tri)
 n=struct.unpack_from("<I",g,12)[0];doc=json.loads(g[20:20+n]);bin=g[28+n:];assert len(bin)==384*3*32
 assert doc["meshes"][0]["primitives"][0]["attributes"]=={"POSITION":0,"NORMAL":1,"TEXCOORD_0":2}
 records=list(struct.iter_unpack("<8f",bin));assert all(abs(math.sqrt(sum(v*v for v in row[3:6]))-1)<1e-6 for row in records)
 assert all(-1e-6<=v<=1.000001 for row in records for v in row[6:])
 assert decode(p)[:2]==(256,256)
 return m["dims"]
