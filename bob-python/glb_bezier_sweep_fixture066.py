import collections,io,json,math,struct,zipfile
Q="Zbuduj bryle po krzywej: 0/0/0; 50/0/20; 50/100/0; 100/100/50 cm promien 5 cm"
BAD=Q.replace("50/0/20","0/0/0")
def verify(data):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","report.json"}
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  raw=z.read("model.glb");r=json.loads(z.read("report.json"))
 L=struct.unpack_from("<I",raw,12)[0];doc=json.loads(raw[20:20+L]);b=raw[28+L:]
 assert doc["accessors"][0]["count"]==3168 and doc["materials"][0]["name"]=="sweep"
 vs=list(struct.iter_unpack("<8f",b));assert len(vs)==3168
 for p in vs:assert abs(math.sqrt(sum(x*x for x in p[3:6]))-1)<1e-6 and all(-1e-6<=x<=1+1e-6 for x in p[6:])
 points=[p[:3] for p in vs];control=((0,0,0),(.5,0,.2),(.5,1,0),(1,1,.5))
 for i in range(33):
  u=i/32;v=1-u
  expected=[v**3*control[0][j]+3*v*v*u*control[1][j]+3*v*u*u*control[2][j]+u**3*control[3][j] for j in range(3)]
  ring=[points[(i*16+j)*6] for j in range(16)] if i<32 else [points[((31*16+j)*6)+5] for j in range(16)]
  center=[sum(p[k] for p in ring)/16 for k in range(3)];assert all(abs(a-b)<1e-6 for a,b in zip(center,expected))
  assert all(abs(math.dist(p,expected)-.05)<1e-6 for p in ring)
 edges=collections.Counter();vol=0
 for a,b,c in zip(points[0::3],points[1::3],points[2::3]):
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
  vol+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
 assert len(edges)==3168 and all(v==1 and edges[b,a]==1 for (a,b),v in edges.items())
 assert abs(vol-.0123470269)<1e-6 and abs(vol-r["signed_volume_m3"])<1e-8 and r["edge_pairs"]==1584 and r["triangles"]==1056
 return r
