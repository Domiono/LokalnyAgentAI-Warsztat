"""Actual curved arch mesh bounds, arc radii, area and material evidence."""
import hashlib,io,json,math,struct,zipfile,collections
from glb_texture_reduce_fixture065 import parse
from png_alpha056 import decode
Q1="Zbuduj kamienny łuk półkolisty: szerokość otworu 100 cm, wysokość prostych boków 120 cm, grubość promieniowa 20 cm, głębokość 30 cm"
Q2="Zrób metalowy łuk półkolisty o szerokości światła otworu 160 cm, wysokości prostych boków 0 cm, grubości 8 cm i głębokości 18 cm"
Q3="Stwórz łuk półkolisty: szerokość otworu 65 cm, wysokość prostych boków 35 cm, grubość 5 cm, głębokość 12 cm"
BAD1=Q1.replace("100 cm","390 cm")
BAD2=Q1.replace("20 cm","1 cm")
BAD3=Q2.replace(", wysokości prostych boków 0 cm","")
BAD4=Q3+" oraz ozdobne ornamenty"
CASES=[("stone",Q1,True),("metal",Q2,True),("solid",Q3,True),("wide",BAD1,False),("thin",BAD2,False),("missing",BAD3,False),("extra",BAD4,False)]
PARAMS={"stone":(1.,1.2,.2,.3),"metal":(1.6,0.,.08,.18),"solid":(.65,.35,.05,.12)}
def verify(blob,case):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","report.json","preview.png"};raw=z.read("model.glb");doc,b=parse(raw);report=json.loads(z.read("report.json"));assert decode(z.read("preview.png"))[0]>0
 w,l,t,d=PARAMS[case];r=w/2;R=r+t;n=report["segments"];count=doc["accessors"][0]["count"];area=vol=0;edges=collections.Counter();vs=[]
 assert 16<=n<=96 and n%2==0 and R*(1-math.cos(math.pi/(2*n)))<=.001
 assert count//3==(n+(2 if l>0 else 0))*8+4
 for i in range(0,count,3):
  xyz=[struct.unpack_from("<3f",b,(i+j)*32) for j in range(3)];vs+=xyz;v,q,p=xyz;ab=[b-a for a,b in zip(v,q)];ac=[b-a for a,b in zip(v,p)];cross=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]);area+=math.sqrt(sum(x*x for x in cross))/2
  vol+=(v[0]*(q[1]*p[2]-q[2]*p[1])+v[1]*(q[2]*p[0]-q[0]*p[2])+v[2]*(q[0]*p[1]-q[1]*p[0]))/6
  for x,y in zip(xyz,xyz[1:]+xyz[:1]):edges[x,y]+=1
 assert all(n==1 and edges[y,x]==1 for (x,y),n in edges.items())
 def eq(x,y):return abs(x-y)<1e-6
 for k,(lo,hi) in enumerate(((-R,R),(0,l+R),(-d/2,d/2))):assert eq(min(v[k] for v in vs),lo) and eq(max(v[k] for v in vs),hi)
 for x,y,z in vs:
  if y>=l-1e-6:assert min(abs(math.hypot(x,y-l)-r),abs(math.hypot(x,y-l)-R))<1e-6
  else:assert eq(abs(x),r) or eq(abs(x),R)
 expected_area=2*t*l+n/2*math.sin(math.pi/n)*(R*R-r*r);assert math.isclose(vol,expected_area*d,rel_tol=1e-6)
 assert math.isclose(area,2*expected_area+(2*(2*l+t)+2*n*math.sin(math.pi/(2*n))*(r+R))*d,rel_tol=1e-6)
 m=doc["materials"][0]["pbrMetallicRoughness"];assert m["metallicFactor"]==(.65 if case=="metal" else 0) and m["roughnessFactor"]==(.4 if case=="metal" else .72 if case=="stone" else .65)
 if case!="solid":
  v=doc["bufferViews"][doc["images"][doc["textures"][m["baseColorTexture"]["index"]]["source"]]["bufferView"]];assert decode(b[v["byteOffset"]:v["byteOffset"]+v["byteLength"]])[:2]==(128,128)
 else:assert "images" not in doc
 return {"segments":n,"volume_m3":vol,"triangles":count//3,"sha":hashlib.sha256(blob).hexdigest()}
