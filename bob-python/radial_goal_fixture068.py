"""Independent actual radial mesh metrics, source cases unseen by earlier model."""
import collections,hashlib,io,json,math,struct,zipfile
CASES=[
 ("cone","Zrób model 3D stożka o wysokości 47 cm i średnicy podstawy 32 cm",[(0,.16),(.47,0)],"9ca0a6"),
 ("cylinder","Chcę walec o średnicy 28 cm i wysokości 51 cm, kolor #b76e79",[(0,.14),(.51,.14)],"b76e79"),
 ("frustum","Stwórz stożek ścięty o promieniu dna 13 cm, wysokości 37 cm i średnicy góry 11 cm, kolor #437e91",[(0,.13),(.37,.055)],"437e91"),
 ("profile","Zbuduj bryłę obrotową 3D. Na wysokości 0 cm średnica 22 cm. Na wysokości 11 cm promień 19 cm. Na wysokości 45 cm średnica 0 cm.",[(0,.11),(.11,.19),(.45,0)],"9ca0a6"),
 ("spindle","Wymodeluj bryłę obrotową. Na wysokości 0 cm promień 0 cm. Na wysokości 24 cm promień 12 cm. Na wysokości 43 cm promień 0 cm.",[(0,0),(.24,.12),(.43,0)],"9ca0a6"),
 ("missing","Zrób model 3D walca o średnicy 22 cm",None,None),
 ("pinch","Zbuduj bryłę obrotową. Na wysokości 0 cm promień 8 cm. Na wysokości 20 cm promień 0 cm. Na wysokości 35 cm promień 7 cm.",None,None),
 ("unknown","Zrób model 3D stożka o wysokości 47 cm i średnicy podstawy 32 cm z otworem 4 cm",None,None),
 ("contradiction","Zrób walec o wysokości 30 cm i promieniu 8 cm oraz średnicy 18 cm",None,None),
]
def verify(raw,name):
 _,_,expected,color=next(x for x in CASES if x[0]==name);assert expected
 from glb_scene060 import inspect
 from png_alpha056 import decode
 from absolute_model064 import linear
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"}
  g=z.read("model.glb");r=json.loads(z.read("report.json"));p=z.read("preview.png")
 assert r["profile_m"]==[list(a) for a in expected];assert r["model_invoked"] is False and r["glb_sha256"]==hashlib.sha256(g).hexdigest()
 assert r["edge_manifold"] and r["solid_capped"] and r["color_srgb"]==color and r["sectors"]==64
 m={};tri=[];inspect(lambda i,n:g[i:i+n],len(g),triangles=tri,metrics=m);R=max(x[1] for x in expected);assert all(abs(a-b)<1e-6 for a,b in zip(m["dims"],(2*R,expected[-1][0],2*R)))
 n=struct.unpack_from("<I",g,12)[0];doc=json.loads(g[20:20+n]);data=g[28+n:];assert doc["materials"][0]["name"]=="rgb_"+color
 assert all(abs(a-b)<1e-6 for a,b in zip(doc["materials"][0]["pbrMetallicRoughness"]["baseColorFactor"],[linear(color[i:i+2]) for i in (0,2,4)]+[1]))
 records=list(struct.iter_unpack("<8f",data));assert len(records)==3*m["triangles"]==3*r["triangles"]
 assert all(abs(math.sqrt(sum(v*v for v in x[3:6]))-1)<1e-6 and all(0<=v<=1 for v in x[6:]) for x in records)
 directed=collections.Counter();vol=0
 for a,b,c in tri:
  a,b,c=(tuple(round(v,8) for v in p) for p in (a,b,c));assert len({a,b,c})==3
  for x,y in ((a,b),(b,c),(c,a)):directed[x,y]+=1
  vol+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
 assert all(v==1 and directed[y,x]==1 for (x,y),v in directed.items())
 ideal=math.pi/3*sum((b[0]-a[0])*(a[1]**2+a[1]*b[1]+b[1]**2) for a,b in zip(expected,expected[1:]))
 assert abs(vol-ideal)/ideal<.002 and abs(vol-r["volume_m3"])<1e-8
 assert decode(p)[:2]==(256,256)
 return {"triangles":m["triangles"],"volume_m3":vol,"dims":m["dims"],"hash":hashlib.sha256(raw).hexdigest()}
