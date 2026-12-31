"""Actual every circular opening, exact pitch, exterior dimensions and manifold."""
import io,json,math,struct,zipfile,collections
from glb_texture_reduce_fixture065 import parse
from png_alpha056 import decode
Q1="Zbuduj metalową perforowaną płytę: szerokość 100 cm, głębokość 60 cm, grubość 3 cm, 5 kolumn i 3 rzędy okrągłych otworów o średnicy 10 cm"
Q2="Zrób kamienną płytę perforowaną o szerokości 120 cm, głębokości 50 cm, grubości 5 cm, 4 kolumny i 2 rzędy okrągłych otworów o średnicy 14 cm"
Q3="Stwórz perforowaną płytę: szerokość 90 cm, głębokość 120 cm, grubość 2 cm, 6 kolumn i 6 rzędów okrągłych otworów o średnicy 8 cm"
BAD1=Q1.replace("10 cm","19 cm")
BAD2=Q3.replace("6 kolumn","7 kolumn")
BAD3=Q2.replace(", grubości 5 cm","")
BAD4=Q3+" oraz pełne zaślepki"
CASES=[("metal",Q1,True),("stone",Q2,True),("solid",Q3,True),("margin",BAD1,False),("count",BAD2,False),("missing",BAD3,False),("extra",BAD4,False)]
PARAMS={"metal":(1.,.6,.03,5,3,.1),"stone":(1.2,.5,.05,4,2,.14),"solid":(.9,1.2,.02,6,6,.08)}
def verify(blob,case):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","report.json","preview.png"};raw=z.read("model.glb");doc,b=parse(raw);report=json.loads(z.read("report.json"));assert decode(z.read("preview.png"))[0]>0
 w,d,h,cols,rows,diam=PARAMS[case];r=diam/2;dx=w/cols;dz=d/rows;n=report["circle_segments"];count=doc["accessors"][0]["count"];area=vol=0;edges=collections.Counter();vs=[]
 assert 16<=n<=136 and report["hole_count"]==cols*rows
 for i in range(0,count,3):
  xyz=[struct.unpack_from("<3f",b,(i+j)*32) for j in range(3)];vs+=xyz;v,p,c=xyz;ab=[b-a for a,b in zip(v,p)];ac=[b-a for a,b in zip(v,c)];cross=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]);area+=math.sqrt(sum(x*x for x in cross))/2
  vol+=(v[0]*(p[1]*c[2]-p[2]*c[1])+v[1]*(p[2]*c[0]-p[0]*c[2])+v[2]*(p[0]*c[1]-p[1]*c[0]))/6
  for x,y in zip(xyz,xyz[1:]+xyz[:1]):edges[x,y]+=1
 assert all(n==1 and edges[y,x]==1 for (x,y),n in edges.items())
 def eq(x,y):return abs(x-y)<1e-6
 for k,(lo,hi) in enumerate(((-w/2,w/2),(0,h),(-d/2,d/2))):assert eq(min(v[k] for v in vs),lo) and eq(max(v[k] for v in vs),hi)
 centers=[(-w/2+(i+.5)*dx,-d/2+(j+.5)*dz) for j in range(rows) for i in range(cols)];holes=[]
 for x,z in centers:
  ring={(a,c) for a,b1,c in vs if abs(b1)<1e-7 and eq(math.hypot(a-x,c-z),r)}
  assert len(ring)==n
  ordered=sorted(ring,key=lambda p:math.atan2(p[1]-z,p[0]-x))
  circle=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(ordered,ordered[1:]+ordered[:1]))/2;holes.append(circle)
  angles=sorted(math.atan2(c-z,a-x)%(2*math.pi) for a,c in ring)
  gap=max((angles[(i+1)%n]-angles[i])%(2*math.pi) for i in range(n));assert r*(1-math.cos(gap/2))<=.0010001
  assert min(dx,dz)/2-r>=.015
 assert math.isclose(vol,(w*d-sum(holes))*h,rel_tol=1e-6)
 assert report["through_openings"] and report["geometric_watertight"]
 m=doc["materials"][0]["pbrMetallicRoughness"];assert m["metallicFactor"]==(.65 if case=="metal" else 0) and m["roughnessFactor"]==(.4 if case=="metal" else .72 if case=="stone" else .65)
 if case!="solid":
  v=doc["bufferViews"][doc["images"][doc["textures"][m["baseColorTexture"]["index"]]["source"]]["bufferView"]];assert decode(b[v["byteOffset"]:v["byteOffset"]+v["byteLength"]])[:2]==(128,128)
 else:assert "images" not in doc
 return {"segments":n,"volume_m3":vol,"triangles":count//3}
