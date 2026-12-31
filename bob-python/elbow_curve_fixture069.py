"""Actual hollow rectangular elbow geometry, clear aperture and volume."""
import io,json,math,struct,zipfile,collections
from glb_texture_reduce_fixture065 import parse
from png_alpha056 import decode
Q1="Zbuduj metalowy zakrzywiony kanał prostokątny: szerokość światła 40 cm, wysokość światła 25 cm, grubość ścian 3 cm, promień osi 80 cm, kąt zgięcia 90 stopni"
Q2="Zrób kamienny zakrzywiony kanał prostokątny o szerokości światła 30 cm, wysokości światła 55 cm, grubości ścian 5 cm, promieniu osi 100 cm i kącie zgięcia 135 stopni"
Q3="Stwórz zakrzywiony kanał prostokątny: szerokość światła 22 cm, wysokość światła 18 cm, grubość ścian 2 cm, promień osi 45 cm, kąt zgięcia 250 stopni"
BAD1=Q1.replace("80 cm","20 cm")
BAD2=Q1.replace("90 stopni","360 stopni")
BAD3=Q2.replace(", grubości ścian 5 cm","")
BAD4=Q3+" oraz niewidoczna zaślepka"
CASES=[("metal",Q1,True),("stone",Q2,True),("solid",Q3,True),("radius",BAD1,False),("angle",BAD2,False),("missing",BAD3,False),("extra",BAD4,False)]
PARAMS={"metal":(.4,.25,.03,.8,90.),"stone":(.3,.55,.05,1.,135.),"solid":(.22,.18,.02,.45,250.)}
def verify(blob,case):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","report.json","preview.png"};raw=z.read("model.glb");doc,b=parse(raw);report=json.loads(z.read("report.json"));assert decode(z.read("preview.png"))[0]>0
 w,h,t,R,deg=PARAMS[case];q=R-w/2-t;Q=R+w/2+t;A=math.radians(deg);n=report["segments"];count=doc["accessors"][0]["count"];area=vol=0;edges=collections.Counter();vs=[]
 assert 8<=n<=128 and Q*(1-math.cos(A/(2*n)))<=.001 and count//3==16*n+16
 for i in range(0,count,3):
  xyz=[struct.unpack_from("<3f",b,(i+j)*32) for j in range(3)];vs+=xyz;v,p,c=xyz;ab=[b-a for a,b in zip(v,p)];ac=[b-a for a,b in zip(v,c)];cross=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]);area+=math.sqrt(sum(x*x for x in cross))/2
  vol+=(v[0]*(p[1]*c[2]-p[2]*c[1])+v[1]*(p[2]*c[0]-p[0]*c[2])+v[2]*(p[0]*c[1]-p[1]*c[0]))/6
  for x,y in zip(xyz,xyz[1:]+xyz[:1]):edges[x,y]+=1
 assert all(n==1 and edges[y,x]==1 for (x,y),n in edges.items())
 def eq(x,y):return abs(x-y)<1e-6
 assert eq(min(v[1] for v in vs),0) and eq(max(v[1] for v in vs),h+2*t)
 expected=set()
 for i in range(n+1):
  a=A*i/n
  for rad,y in ((q,0),(Q,0),(Q,h+2*t),(q,h+2*t),(q+t,t),(Q-t,t),(Q-t,h+t),(q+t,h+t)):
   expected.add(tuple(round(v,5) for v in (rad*math.cos(a),y,rad*math.sin(a))))
 actual={tuple(round(v,5) for v in p) for p in vs};assert len(actual)==len(expected)
 for a in actual:assert min(sum((x-y)**2 for x,y in zip(a,b)) for b in expected)<3.1e-10
 assert math.isclose(vol,n*math.sin(A/n)*R*((w+2*t)*(h+2*t)-w*h),rel_tol=1e-6)
 assert report["open_ends"] and report["geometric_watertight"]
 m=doc["materials"][0]["pbrMetallicRoughness"];assert m["metallicFactor"]==(.65 if case=="metal" else 0) and m["roughnessFactor"]==(.4 if case=="metal" else .72 if case=="stone" else .65)
 if case!="solid":
  v=doc["bufferViews"][doc["images"][doc["textures"][m["baseColorTexture"]["index"]]["source"]]["bufferView"]];assert decode(b[v["byteOffset"]:v["byteOffset"]+v["byteLength"]])[:2]==(128,128)
 else:assert "images" not in doc
 return {"segments":n,"volume_m3":vol,"triangles":count//3}
