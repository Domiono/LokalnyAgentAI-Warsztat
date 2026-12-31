"""Independent geometry and material checks for two unrelated prose scenes."""
import io,json,math,struct,zipfile
from glb_pbr_bind_fixture065 import parse
Q="Zrob model 3D ekspozytora. Blat to brazowa drewniana plyta o wymiarach 80 na 50 na 4 cm, ze spodem 70 cm nad ziemia. Pod blatem daj cztery czarne metalowe nogi o wymiarach 5 na 5 na 70 cm, po jednej w kazdym narozniku, 3 cm od krawedzi. Na blacie postaw trzy czerwone walce o nazwie kubek, o srednicy 8 cm i wysokosci 12 cm, w rzedzie wzdluz szerokosci co 20 cm."
Q2="Zrob model 3D ozdoby. Podstawa to szara kamienna plyta o szerokosci 60 cm, glebokosci 40 cm i grubosci 5 cm, na ziemi. Na podstawie poloz szara drewniana plyte o nazwie platforma, 40 na 30 na 4 cm. Na niej postaw cztery zolte kule o nazwie ozdoba, o srednicy 6 cm, w okregu o promieniu 10 cm."
BAD=Q.replace("co 20 cm","co 3 cm")
AMBIG=Q2.replace("o srednicy 6 cm","o srednicy 6 cm, z niebieskim napisem")
def verify(blob,which=1):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"}
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  doc,bin=parse(z.read("model.glb"));r=json.loads(z.read("recipe.json"));report=json.loads(z.read("report.json"))
 assert r["name"]=="model_z_opisu"
 p={x["name"]:x for x in r["parts"]};m={x["id"]:x for x in r["materials"]};boxes={};tri=0
 for node in doc["nodes"]:
  prim=doc["meshes"][node["mesh"]]["primitives"][0];a=doc["accessors"][prim["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]];start=v.get("byteOffset",0)+a.get("byteOffset",0)
  points=[struct.unpack_from("<3f",bin,start+i*v["byteStride"]) for i in range(a["count"])]
  b=[[min(x[k] for x in points) for k in range(3)],[max(x[k] for x in points) for k in range(3)]]
  boxes[node["name"]]=b;tri+=len(points)//3
  assert "NORMAL" in prim["attributes"] and "TEXCOORD_0" in prim["attributes"]
  expected=m[p[node["name"]]["material"]];material=doc["materials"][prim["material"]]["pbrMetallicRoughness"]
  assert abs(material["roughnessFactor"]-expected["roughness"])<1e-8 and abs(material["metallicFactor"]-expected["metallic"])<1e-8
  assert ("baseColorTexture" in material)==(expected["texture"]!="solid")
 def close(a,b):return abs(a-b)<1e-6
 def surface(n):return m[p[n]["material"]]["texture"]
 def mid(b,k):return (b[0][k]+b[1][k])/2
 assert len(boxes)==report["parts"]==len(p) and tri==report["triangles"]
 if which==1:
  assert len(boxes)==8 and tri==348 and len(doc["images"])==2 and surface("blat")=="wood"
  assert all(close(x,y) for x,y in zip(report["dimensions_m"],(.8,.86,.5)))
  for k in range(1,5):
   b=boxes["noga_"+str(k)];assert surface("noga_"+str(k))=="metal" and close(b[0][1],0) and close(b[1][1],boxes["blat"][0][1])
   assert close(abs(mid(b,0)),.345) and close(abs(mid(b,2)),.195)
  for k in range(1,4):
   b=boxes["kubek_"+str(k)];assert close(b[0][1],boxes["blat"][1][1]) and close(mid(b,0),(k-2)*.2)
 else:
  assert len(boxes)==6 and tri==2136 and len(doc["images"])==2 and surface("podstawa")=="stone" and surface("platforma")=="wood"
  assert p["podstawa"]["material"]!=p["platforma"]["material"]
  assert m[p["podstawa"]["material"]]["color"]==m[p["platforma"]["material"]]["color"]
  assert all(close(x,y) for x,y in zip(report["dimensions_m"],(.6,.15,.4)))
  assert close(boxes["platforma"][0][1],boxes["podstawa"][1][1])
  for k in range(1,5):
   b=boxes["ozdoba_"+str(k)];assert close(b[0][1],boxes["platforma"][1][1])
   assert close(math.hypot(mid(b,0),mid(b,2)),.1)
 return report
