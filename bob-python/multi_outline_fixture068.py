import collections,hashlib,io,json,math,struct,zipfile
CASES=[
 ("two","Zbuduj bryłę 3D z obrysu z otworami o wysokości 18 cm. Obrys zewnętrzny: 0/0; 90/0; 90/65; 0/65 cm. Otwór: 10/10; 35/13; 21/32 cm. Otwór: 55/16; 70/11; 80/24; 72/43; 51/36 cm.",18,[[[0,0],[90,0],[90,65],[0,65]],[[10,10],[35,13],[21,32]],[[55,16],[70,11],[80,24],[72,43],[51,36]]],[(.21,.19),(.65,.27)],[(.05,.05),(.44,.55)]),
 ("three","Stwórz model 3D z obrysu z otworami o wysokości 11 cm. Obrys: -50/-40; 60/-40; 60/20; 20/20; 20/55; -50/55 cm. Otwór: -40/-25; -18/-25; -18/-5; -40/-5 cm. Otwór: -42/12; -20/8; -26/34; -40/40 cm. Otwór: 28/-26; 48/-15; 37/2 cm.",11,[[[-50,-40],[60,-40],[60,20],[20,20],[20,55],[-50,55]],[[-40,-25],[-18,-25],[-18,-5],[-40,-5]],[[-42,12],[-20,8],[-26,34],[-40,40]],[[28,-26],[48,-15],[37,2]]],[(-.28,-.15),(-.32,.22),(.37,-.13)],[(.0,.0),(-.05,.40)]),
 ("one","Wytłocz bryłę z obrysu o wysokości 23 cm. Obrys: 0/0; 75/5; 64/53; 31/40; 0/60; -10/27 cm. Otwór: 15/14; 39/15; 39/25; 29/25; 29/32; 15/32 cm.",23,[[[0,0],[75,5],[64,53],[31,40],[0,60],[-10,27]],[[15,14],[39,15],[39,25],[29,25],[29,32],[15,32]]],[(.21,.22)],[(.05,.11),(.5,.2)]),
 ("touch","Zbuduj bryłę 3D z obrysu o wysokości 12 cm. Obrys: 0/0; 40/0; 40/40; 0/40 cm. Otwór: 0/10; 20/10; 20/25 cm.",None,None,None,None),
 ("nested","Zbuduj bryłę 3D z obrysu o wysokości 12 cm. Obrys: 0/0; 60/0; 60/50; 0/50 cm. Otwór: 10/10; 40/10; 40/40; 10/40 cm. Otwór: 15/15; 25/15; 20/25 cm.",None,None,None,None),
 ("overlap","Zbuduj bryłę 3D z obrysu o wysokości 12 cm. Obrys: 0/0; 60/0; 60/50; 0/50 cm. Otwór: 10/10; 40/10; 40/40; 10/40 cm. Otwór: 25/25; 50/20; 45/45 cm.",None,None,None,None),
]
def area(p):return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1])))/20000
def verify(raw,name):
 _,_,h,loops,voids,solid=next(x for x in CASES if x[0]==name);assert loops
 from glb_scene060 import inspect
 from png_alpha056 import decode
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"}
  g=z.read("model.glb");r=json.loads(z.read("report.json"));p=z.read("preview.png")
 assert r["outlines_cm"]==loops and r["height_cm"]==h and r["model_invoked"] is False
 assert r["glb_sha256"]==hashlib.sha256(g).hexdigest() and r["edge_manifold"] and r["vertex_manifold"] and r["holes"]==r["genus"]==len(loops)-1
 outer=loops[0];dims=((max(x for x,z in outer)-min(x for x,z in outer))/100,h/100,(max(z for x,z in outer)-min(z for x,z in outer))/100)
 m={};tri=[];inspect(lambda i,n:g[i:i+n],len(g),triangles=tri,metrics=m);assert all(abs(a-b)<1e-6 for a,b in zip(m["dims"],dims))
 n=struct.unpack_from("<I",g,12)[0];doc=json.loads(g[20:20+n]);data=g[28+n:];assert doc["materials"][0]["name"]=="solid"
 records=list(struct.iter_unpack("<8f",data));assert len(records)==3*m["triangles"]==3*r["triangles"]
 assert all(abs(math.sqrt(sum(v*v for v in x[3:6]))-1)<1e-6 and all(-1e-6<=v<=1.000001 for v in x[6:]) for x in records)
 directed=collections.Counter();vs=set();vol=0
 for a,b,c in tri:
  a,b,c=(tuple(round(v,8) for v in p) for p in (a,b,c));assert len({a,b,c})==3;vs.update((a,b,c))
  for x,y in ((a,b),(b,c),(c,a)):directed[x,y]+=1
  vol+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
 assert all(v==1 and directed[y,x]==1 for (x,y),v in directed.items());assert len(vs)-len(directed)//2+len(tri)==2-2*(len(loops)-1)
 A=area(outer)-sum(area(p) for p in loops[1:]);expected=A*h/100
 assert math.isclose(A,r["area_m2"]) and abs(vol-expected)<1e-7 and abs(vol-r["volume_m3"])<1e-8
 assert decode(p)[:2]==(256,256)
 return {"triangles":m["triangles"],"volume_m3":vol,"dims":m["dims"],"hash":hashlib.sha256(raw).hexdigest()}
