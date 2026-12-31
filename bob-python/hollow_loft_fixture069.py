"""Actual variable hollow rectangular sections and integrated material volume."""
import io,json,math,struct,zipfile,collections
from glb_texture_reduce_fixture065 import parse
from png_alpha056 import decode
Q1="Zbuduj metalową pustą bryłę z prostokątnych przekrojów: grubość ścian 3 cm; na wysokości 0 cm światło 60x40 cm; na wysokości 50 cm światło 40x30 cm, środek 10/5 cm; na wysokości 90 cm światło 20x20 cm, środek 15/10 cm"
Q2="Zrób kamienną pustą bryłę z prostokątnych przekrojów: grubość ścian 5 cm; na 0 cm światło 45x35 cm, środek -10/0 cm; na 30 cm światło 70x50 cm, środek -5/10 cm; na 65 cm światło 30x65 cm, środek 15/-5 cm; na 100 cm światło 50x40 cm"
Q3="Stwórz pustą bryłę z prostokątnych przekrojów: grubość ścian 2 cm; na 0 cm światło 30x20 cm; na 75 cm światło 50x40 cm, środek -15/20 cm"
BAD1=Q1.replace("na wysokości 50 cm","na wysokości 0 cm")
BAD2=Q1.replace("60x40 cm","400x40 cm")
BAD3=Q2.replace("grubość ścian 5 cm","grubość ścian 0 cm")
BAD4=Q3+" oraz pełna zaślepka"
CASES=[("metal",Q1,True),("stone",Q2,True),("solid",Q3,True),("height",BAD1,False),("width",BAD2,False),("wall",BAD3,False),("extra",BAD4,False)]
PARAMS={"metal":(.03,[(0,.6,.4,0,0),(.5,.4,.3,.1,.05),(.9,.2,.2,.15,.1)]),"stone":(.05,[(0,.45,.35,-.1,0),(.3,.7,.5,-.05,.1),(.65,.3,.65,.15,-.05),(1.,.5,.4,0,0)]),"solid":(.02,[(0,.3,.2,0,0),(.75,.5,.4,-.15,.2)])}
def verify(blob,case):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","report.json","preview.png"};raw=z.read("model.glb");doc,b=parse(raw);report=json.loads(z.read("report.json"));assert decode(z.read("preview.png"))[0]>0
 t,rows=PARAMS[case];n=len(rows);count=doc["accessors"][0]["count"];area=vol=0;edges=collections.Counter();vs=[]
 assert count//3==16*n
 for i in range(0,count,3):
  xyz=[struct.unpack_from("<3f",b,(i+j)*32) for j in range(3)];vs+=xyz;v,p,c=xyz;ab=[b-a for a,b in zip(v,p)];ac=[b-a for a,b in zip(v,c)];cross=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]);area+=math.sqrt(sum(x*x for x in cross))/2
  vol+=(v[0]*(p[1]*c[2]-p[2]*c[1])+v[1]*(p[2]*c[0]-p[0]*c[2])+v[2]*(p[0]*c[1]-p[1]*c[0]))/6
  for x,y in zip(xyz,xyz[1:]+xyz[:1]):edges[x,y]+=1
 assert all(n==1 and edges[y,x]==1 for (x,y),n in edges.items())
 def eq(x,y):return abs(x-y)<1e-6
 assert eq(min(v[1] for v in vs),0) and eq(max(v[1] for v in vs),rows[-1][0])
 expected=set()
 for y,w,d,x,z in rows:
  for a,b1 in ((w/2,d/2),(w/2+t,d/2+t)):
   for sx in (-1,1):
    for sz in (-1,1):expected.add(tuple(round(v,5) for v in (x+sx*a,y,z+sz*b1)))
 actual={tuple(round(v,5) for v in p) for p in vs};assert actual==expected
 areas=[2*t*(w+d)+4*t*t for y,w,d,x,z in rows]
 assert math.isclose(vol,sum((rows[i+1][0]-rows[i][0])*(areas[i]+areas[i+1])/2 for i in range(n-1)),rel_tol=1e-6)
 assert report["open_ends"] and report["geometric_watertight"] and report["wall_measurement"]=="cross_section"
 m=doc["materials"][0]["pbrMetallicRoughness"];assert m["metallicFactor"]==(.65 if case=="metal" else 0) and m["roughnessFactor"]==(.4 if case=="metal" else .72 if case=="stone" else .65)
 if case!="solid":
  v=doc["bufferViews"][doc["images"][doc["textures"][m["baseColorTexture"]["index"]]["source"]]["bufferView"]];assert decode(b[v["byteOffset"]:v["byteOffset"]+v["byteLength"]])[:2]==(128,128)
 else:assert "images" not in doc
 return {"sections":n,"volume_m3":vol,"triangles":count//3}
