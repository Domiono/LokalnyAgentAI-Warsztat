"""Independent actual through-bore tests, including nonconstant inner/outer profile."""
import collections,hashlib,io,json,math,struct,zipfile
CASES=[
 ("tube","Zrób rurę o wysokości 53 cm, średnicy zewnętrznej 28 cm i wewnętrznej 18 cm",[(0,.14,.09),(.53,.14,.09)],"9ca0a6"),
 ("flare","Zbuduj bryłę obrotową z otworem na wylot. Na wysokości 0 cm średnica zewnętrzna 24 cm i wewnętrzna 10 cm. Na wysokości 29 cm średnica zewnętrzna 38 cm i wewnętrzna 16 cm. Na wysokości 47 cm średnica zewnętrzna 21 cm i wewnętrzna 13 cm.",[(0,.12,.05),(.29,.19,.08),(.47,.105,.065)],"9ca0a6"),
 ("neck","Wymodeluj bryłę obrotową 3D z otworem na wylot. Na wysokości 0 cm promień zewnętrzny 13 cm i wewnętrzny 7 cm. Na wysokości 15 cm promień zewnętrzny 8 cm i wewnętrzny 2,5 cm. Na wysokości 36 cm promień zewnętrzny 9 cm i wewnętrzny 4 cm, kolor #537f92",[(0,.13,.07),(.15,.08,.025),(.36,.09,.04)],"537f92"),
 ("zero","Zrób rurę o wysokości 53 cm i średnicy zewnętrznej 28 cm i wewnętrznej 0 cm",None,None),
 ("thin","Chcę tuleję o długości 15 cm, średnicy zewnętrznej 14 cm i wewnętrznej 13,9 cm",None,None),
 ("pinch","Zbuduj bryłę obrotową z otworem na wylot. Na wysokości 0 cm promień zewnętrzny 12 cm i wewnętrzny 8 cm. Na wysokości 20 cm promień zewnętrzny 10 cm i wewnętrzny 11 cm.",None,None),
 ("mixed","Zbuduj bryłę obrotową z otworem na wylot. Na wysokości 0 cm średnica zewnętrzna 12 cm i promień wewnętrzny 3 cm. Na wysokości 20 cm średnica zewnętrzna 12 cm i wewnętrzna 8 cm.",None,None),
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
 assert r["edge_manifold"] and r["vertex_manifold"] and r["open_ends"] and r["genus"]==1 and r["color_srgb"]==color and r["sectors"]==64
 assert math.isclose(r["min_bore_diameter_m"],2*min(x[2] for x in expected)) and math.isclose(r["min_radial_wall_m"],min(x[1]-x[2] for x in expected))
 m={};tri=[];inspect(lambda i,n:g[i:i+n],len(g),triangles=tri,metrics=m);R=max(x[1] for x in expected);assert all(abs(a-b)<1e-6 for a,b in zip(m["dims"],(2*R,expected[-1][0],2*R)))
 n=struct.unpack_from("<I",g,12)[0];doc=json.loads(g[20:20+n]);data=g[28+n:];assert doc["materials"][0]["name"]=="rgb_"+color
 assert all(abs(a-b)<1e-6 for a,b in zip(doc["materials"][0]["pbrMetallicRoughness"]["baseColorFactor"],[linear(color[i:i+2]) for i in (0,2,4)]+[1]))
 records=list(struct.iter_unpack("<8f",data));assert len(records)==3*m["triangles"]==3*r["triangles"]==3*64*4*len(expected)
 assert all(abs(math.sqrt(sum(v*v for v in x[3:6]))-1)<1e-6 and all(0<=v<=1 for v in x[6:]) for x in records)
 directed=collections.Counter();vs=set();vol=0
 for a,b,c in tri:
  a,b,c=(tuple(round(v,8) for v in p) for p in (a,b,c));assert len({a,b,c})==3;vs.update((a,b,c))
  for x,y in ((a,b),(b,c),(c,a)):directed[x,y]+=1
  vol+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
 assert all(v==1 and directed[y,x]==1 for (x,y),v in directed.items());assert len(vs)-len(directed)//2+len(tri)==0
 # Verify actual sampled radii at each source height, no solid axis vertices.
 for h,outer,inner in expected:
  rings=[math.hypot(x,z) for x,y,z in vs if abs(y-h)<1e-6];assert len(rings)==128
  assert sum(abs(v-outer)<1e-6 for v in rings)==64 and sum(abs(v-inner)<1e-6 for v in rings)==64
 ideal=math.pi/3*sum((b[0]-a[0])*(a[1]**2+a[1]*b[1]+b[1]**2-a[2]**2-a[2]*b[2]-b[2]**2) for a,b in zip(expected,expected[1:]))
 assert abs(vol-ideal)/ideal<.002 and abs(vol-r["volume_m3"])<1e-8
 assert decode(p)[:2]==(256,256)
 return {"triangles":m["triangles"],"volume_m3":vol,"dims":m["dims"],"hash":hashlib.sha256(raw).hexdigest()}
