import collections,io,json,math,struct,zipfile
Q="Utworz bryle z przekrojow: 0 cm prostokat 80x40 cm; 40 cm owal 65x30 cm srodek 5/0 cm; 100 cm okrag 20x20 cm srodek 15/0 cm"
BAD=Q.replace("40 cm owal","0 cm owal")
def verify(data):
 with zipfile.ZipFile(io.BytesIO(data)) as archive:
  assert set(archive.namelist())=={"model.glb","preview.png","report.json"}
  assert archive.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  raw=archive.read("model.glb");r=json.loads(archive.read("report.json"))
 assert raw[:4]==b"glTF" and struct.unpack_from("<I",raw,8)[0]==len(raw)
 L=struct.unpack_from("<I",raw,12)[0];doc=json.loads(raw[20:20+L]);b=raw[28+L:]
 assert doc["accessors"][0]["count"]==288 and doc["materials"][0]["name"]=="loft"
 vs=list(struct.iter_unpack("<8f",b));assert len(vs)==288
 for p in vs:assert abs(math.sqrt(sum(x*x for x in p[3:6]))-1)<1e-6 and all(-1e-6<=x<=1+1e-6 for x in p[6:])
 points=[p[:3] for p in vs]
 for h,w,d,x in ((0,.8,.4,0),(.4,.65,.3,.05),(1,.2,.2,.15)):
  ring=[p for p in points if abs(p[1]-h)<1e-6]
  assert ring and all(abs(v-e)<1e-6 for v,e in ((min(p[0] for p in ring),x-w/2),(max(p[0] for p in ring),x+w/2),(min(p[2] for p in ring),-d/2),(max(p[2] for p in ring),d/2)))
 edges=collections.Counter();vol=0
 for a,b,c in zip(points[0::3],points[1::3],points[2::3]):
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
  vol+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
 assert len(edges)==288 and all(count==1 and edges[b,a]==1 for (a,b),count in edges.items())
 assert abs(vol-.1427043)<1e-6 and abs(vol-r["signed_volume_m3"])<1e-8
 assert r["edge_pairs"]==144 and r["closed_geometric_edge_manifold"] is True and r["triangles"]==96
 return r
