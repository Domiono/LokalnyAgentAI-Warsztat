"""Actual helical ribbon geometry: arc stations, pitch and material."""
import io,json,math,struct,zipfile,collections
from glb_texture_reduce_fixture065 import parse
from png_alpha056 import decode
Q1="Zbuduj metalową spiralną pochylnię: promień wewnętrzny 50 cm, szerokość 40 cm, obrót 450 stopni, wznios 120 cm, grubość pionowa 8 cm"
Q2="Zrób kamienną pochylnię spiralną o promieniu wewnętrznym 75 cm, szerokości 50 cm, obrocie 180 stopni, wzniosie 45 cm i grubości pionowej 10 cm"
Q3="Stwórz spiralną pochylnię: promień wewnętrzny 40 cm, szerokość 25 cm, obrót 720 stopni, wznios 160 cm, grubość 6 cm"
BAD1=Q1.replace("120 cm","8 cm")
BAD2=Q1.replace("50 cm","195 cm")
BAD3=Q2.replace(", wzniosie 45 cm","")
BAD4=Q3+" oraz ozdobne poręcze"
CASES=[("metal",Q1,True),("stone",Q2,True),("solid",Q3,True),("overlap",BAD1,False),("wide",BAD2,False),("missing",BAD3,False),("extra",BAD4,False)]
PARAMS={"metal":(.5,.4,450.,1.2,.08),"stone":(.75,.5,180.,.45,.1),"solid":(.4,.25,720.,1.6,.06)}
def verify(blob,case):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","report.json","preview.png"};raw=z.read("model.glb");doc,b=parse(raw);report=json.loads(z.read("report.json"));assert decode(z.read("preview.png"))[0]>0
 r,w,deg,h,t=PARAMS[case];R=r+w;A=math.radians(deg);n=report["segments"];count=doc["accessors"][0]["count"];area=vol=0;edges=collections.Counter();vs=[]
 assert 8<=n<=256 and R*(1-math.cos(A/(2*n)))<=.001 and count//3==8*n+4
 for i in range(0,count,3):
  xyz=[struct.unpack_from("<3f",b,(i+j)*32) for j in range(3)];vs+=xyz;v,q,p=xyz;ab=[b-a for a,b in zip(v,q)];ac=[b-a for a,b in zip(v,p)];cross=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]);area+=math.sqrt(sum(x*x for x in cross))/2
  vol+=(v[0]*(q[1]*p[2]-q[2]*p[1])+v[1]*(q[2]*p[0]-q[0]*p[2])+v[2]*(q[0]*p[1]-q[1]*p[0]))/6
  for x,y in zip(xyz,xyz[1:]+xyz[:1]):edges[x,y]+=1
 assert all(n==1 and edges[y,x]==1 for (x,y),n in edges.items())
 def eq(x,y):return abs(x-y)<1e-6
 assert eq(min(v[1] for v in vs),0) and eq(max(v[1] for v in vs),h+t)
 expected=set()
 for i in range(n+1):
  a=A*i/n;z=h*i/n
  for radius in (r,R):
   for y in (z,z+t):expected.add(tuple(round(v,5) for v in (radius*math.cos(a),y,radius*math.sin(a))))
 actual={tuple(round(v,5) for v in p) for p in vs}
 # Float32 rounding at a decimal threshold may differ by one unit; verify nearest full precision.
 assert len(actual)==len(expected)
 for a in actual:assert min(sum((x-y)**2 for x,y in zip(a,b)) for b in expected)<3.1e-10
 assert math.isclose(vol,n/2*math.sin(A/n)*(R*R-r*r)*t,rel_tol=1e-6)
 if deg>=360:assert report["conservative_turn_clearance_m"]>=.015
 m=doc["materials"][0]["pbrMetallicRoughness"];assert m["metallicFactor"]==(.65 if case=="metal" else 0) and m["roughnessFactor"]==(.4 if case=="metal" else .72 if case=="stone" else .65)
 if case!="solid":
  v=doc["bufferViews"][doc["images"][doc["textures"][m["baseColorTexture"]["index"]]["source"]]["bufferView"]];assert decode(b[v["byteOffset"]:v["byteOffset"]+v["byteLength"]])[:2]==(128,128)
 else:assert "images" not in doc
 return {"segments":n,"volume_m3":vol,"triangles":count//3}
