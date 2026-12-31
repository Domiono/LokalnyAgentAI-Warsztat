"""Actual rounded enclosure radial thickness and independent volume."""
import io,json,math,struct,zipfile,collections
from glb_texture_reduce_fixture065 import parse
from png_alpha056 import decode
Q1="Zbuduj kamienny otwarty pojemnik z zaokrąglonymi narożnikami: szerokość zewnętrzna 60 cm, głębokość 40 cm, wysokość 35 cm, promień narożników 8 cm, grubość ścian 3 cm, grubość dna 5 cm"
Q2="Zrób metalowy pojemnik z zaokrąglonymi narożnikami o szerokości zewnętrznej 95 cm, głębokości 50 cm, wysokości 22 cm, promieniu narożników 15 cm, grubości ścian 2 cm i grubości dna 3 cm"
Q3="Stwórz otwarty pojemnik z zaokrąglonymi narożnikami: szerokość zewnętrzna 35 cm, głębokość 28 cm, wysokość 45 cm, promień narożników 5 cm, grubość ścian 2 cm, grubość dna 7 cm"
BAD1=Q1.replace("8 cm","2 cm")
BAD2=Q1.replace("8 cm","20 cm")
BAD3=Q2.replace("3 cm","22 cm")
BAD4=Q3+" oraz pełna pokrywka"
CASES=[("stone",Q1,True),("metal",Q2,True),("solid",Q3,True),("inner_radius",BAD1,False),("outer_radius",BAD2,False),("floor",BAD3,False),("extra",BAD4,False)]
PARAMS={"stone":(.6,.4,.35,.08,.03,.05),"metal":(.95,.5,.22,.15,.02,.03),"solid":(.35,.28,.45,.05,.02,.07)}
def verify(blob,case):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","report.json","preview.png"};raw=z.read("model.glb");doc,b=parse(raw);report=json.loads(z.read("report.json"));assert decode(z.read("preview.png"))[0]>0
 w,d,H,r,t,f=PARAMS[case];n=report["quarter_segments"];count=doc["accessors"][0]["count"];area=vol=0;edges=collections.Counter();vs=[]
 assert 4<=n<=32 and r*(1-math.cos(math.pi/(4*n)))<=.001 and count//3==32*(n+1)
 for i in range(0,count,3):
  xyz=[struct.unpack_from("<3f",b,(i+j)*32) for j in range(3)];vs+=xyz;v,p,c=xyz;ab=[b-a for a,b in zip(v,p)];ac=[b-a for a,b in zip(v,c)];cross=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]);area+=math.sqrt(sum(x*x for x in cross))/2
  vol+=(v[0]*(p[1]*c[2]-p[2]*c[1])+v[1]*(p[2]*c[0]-p[0]*c[2])+v[2]*(p[0]*c[1]-p[1]*c[0]))/6
  for x,y in zip(xyz,xyz[1:]+xyz[:1]):edges[x,y]+=1
 assert all(n==1 and edges[y,x]==1 for (x,y),n in edges.items())
 def eq(x,y):return abs(x-y)<1e-6
 for k,(lo,hi) in enumerate(((-w/2,w/2),(0,H),(-d/2,d/2))):assert eq(min(v[k] for v in vs),lo) and eq(max(v[k] for v in vs),hi)
 expected={(0.,0.,0.),(0.,round(f,5),0.)}
 for y,rr in ((0,r),(H,r),(f,r-t),(H,r-t)):
  for k,(cx,cz) in enumerate(((w/2-r,d/2-r),(-w/2+r,d/2-r),(-w/2+r,-d/2+r),(w/2-r,-d/2+r))):
   for j in range(n+1):
    a=math.pi/2*(k+j/n);expected.add(tuple(round(v,5) for v in (cx+rr*math.cos(a),y,cz+rr*math.sin(a))))
 actual={tuple(round(v,5) for v in p) for p in vs};assert actual==expected
 def section(ww,dd,rr):return ww*dd-(4-2*n*math.sin(math.pi/(2*n)))*rr*rr
 assert math.isclose(vol,section(w,d,r)*H-section(w-2*t,d-2*t,r-t)*(H-f),rel_tol=1e-6)
 assert report["open_top"] and report["geometric_watertight"] and report["floor_m"]==f
 m=doc["materials"][0]["pbrMetallicRoughness"];assert m["metallicFactor"]==(.65 if case=="metal" else 0) and m["roughnessFactor"]==(.4 if case=="metal" else .72 if case=="stone" else .65)
 if case!="solid":
  v=doc["bufferViews"][doc["images"][doc["textures"][m["baseColorTexture"]["index"]]["source"]]["bufferView"]];assert decode(b[v["byteOffset"]:v["byteOffset"]+v["byteLength"]])[:2]==(128,128)
 else:assert "images" not in doc
 return {"segments":n,"volume_m3":vol,"triangles":count//3}
