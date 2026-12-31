import collections,io,json,math,struct,zipfile
Q="Zbuduj sciane z otworami: 420x280x20 cm otwory: 40/0/90/210; 200/100/120/100 cm"
BAD=Q.replace("200/100","100/100")
def verify(data):
 with zipfile.ZipFile(io.BytesIO(data)) as archive:
  assert set(archive.namelist())=={"model.glb","preview.png","report.json"}
  assert archive.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  raw=archive.read("model.glb");r=json.loads(archive.read("report.json"))
 L=struct.unpack_from("<I",raw,12)[0];doc=json.loads(raw[20:20+L]);b=raw[28+L:]
 assert doc["accessors"][0]["count"]==360
 vs=list(struct.iter_unpack("<8f",b));assert len(vs)==360
 for p in vs:assert abs(math.sqrt(sum(x*x for x in p[3:6]))-1)<1e-6 and all(-1e-6<=x<=1+1e-6 for x in p[6:])
 points=[p[:3] for p in vs]
 edges=collections.Counter();vol=0;face_area=0
 for a,b,c in zip(points[0::3],points[1::3],points[2::3]):
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
  vol+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
  if abs(a[2]-.1)<1e-6 and abs(b[2]-.1)<1e-6 and abs(c[2]-.1)<1e-6:
   face_area+=abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2
   x0,x1=min(p[0] for p in (a,b,c))+2.1,max(p[0] for p in (a,b,c))+2.1;y0,y1=min(p[1] for p in (a,b,c)),max(p[1] for p in (a,b,c))
   for x,y,w,h in ((.4,0,.9,2.1),(2,1,1.2,1)):
    assert min(x1,x+w)-max(x0,x)<1e-6 or min(y1,y+h)-max(y0,y)<1e-6
 assert len(edges)==360 and all(v==1 and edges[b,a]==1 for (a,b),v in edges.items())
 assert abs(vol-1.734)<1e-6 and abs(vol-r["volume_m3"])<1e-8 and abs(face_area-8.67)<1e-6
 assert r["edge_pairs"]==180 and r["closed_geometric_edge_manifold"] is True and r["triangles"]==120
 return r
