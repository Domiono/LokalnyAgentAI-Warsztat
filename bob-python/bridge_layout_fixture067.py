"""Actual multi-level bridge layout: two different support orientations and independent checks."""
import io,json,struct,math,zipfile
from glb_pbr_bind_fixture065 import parse
Q="Zrob model 3D regalu. Podstawa to brazowa drewniana plyta o wymiarach 80 na 40 na 4 cm, na ziemi. Na podstawie ustaw dwie czarne metalowe plyty o nazwie boki, 4 na 36 na 35 cm, po lewej i prawej stronie, 2 cm od krawedzi. Na obu bokach poloz szara drewniana plyte o nazwie polka, 80 na 40 na 3 cm. Na polce ustaw dwie zielone plyty o nazwie wsporniki, 4 na 36 na 30 cm, po lewej i prawej stronie, 3 cm od krawedzi. Na obu wspornikach poloz brazowa drewniana plyte o nazwie dach, 80 na 40 na 3 cm."
Q2="Zrob model 3D stojaka. Platforma to szara kamienna plyta 60 na 80 na 5 cm, na ziemi. Na platformie ustaw dwa czarne metalowe prostopadlosciany o nazwie slupki, 50 na 5 na 25 cm, z przodu i z tylu, 3 cm od krawedzi. Na obu slupkach poloz brazowa drewniana plyte o nazwie blat, 58 na 80 na 4 cm. Na blacie postaw czerwony walec o nazwie ozdoba, o srednicy 12 cm i wysokosci 15 cm."
BAD=Q.replace("polka, 80 na 40","polka, 65 na 40")
BAD2=Q2.replace("50 na 5 na 25","50 na 46 na 25")
def verify(blob,which=1):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"}
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  doc,bin=parse(z.read("model.glb"));r=json.loads(z.read("recipe.json"));report=json.loads(z.read("report.json"))
 boxes={};tri=0;parts={p["name"]:p for p in r["parts"]};mats={m["id"]:m for m in r["materials"]}
 for node in doc["nodes"]:
  prim=doc["meshes"][node["mesh"]]["primitives"][0];a=doc["accessors"][prim["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]];start=v.get("byteOffset",0)+a.get("byteOffset",0)
  points=[struct.unpack_from("<3f",bin,start+i*v["byteStride"]) for i in range(a["count"])]
  b=[[min(x[k] for x in points) for k in range(3)],[max(x[k] for x in points) for k in range(3)]]
  boxes[node["name"]]=b;tri+=len(points)//3
  assert "NORMAL" in prim["attributes"] and "TEXCOORD_0" in prim["attributes"]
 def close(a,b):return abs(a-b)<1e-6
 def surface(n):return mats[parts[n]["material"]]["texture"]
 def mid(b,k):return (b[0][k]+b[1][k])/2
 def supports(base,pair,bridge,axis,offset,top):
  b=boxes[bridge]
  for i in (1,2):
   a=boxes[f"{pair}_{i}"];assert close(a[0][1],boxes[base][1][1]) and close(a[1][1],b[0][1])
   assert close(abs(mid(a,axis)),offset) and close(a[1][1],top)
   assert all(b[0][k]<=a[0][k]+1e-7 and b[1][k]>=a[1][k]-1e-7 for k in (0,2))
  assert boxes[bridge][1][axis]>=boxes[pair+"_1"][1][axis]
 assert tri==report["triangles"] and len(boxes)==report["parts"]
 if which==1:
  assert len(boxes)==7 and tri==84 and all(close(a,b) for a,b in zip(report["dimensions_m"],(.8,.75,.4)))
  supports("podstawa","boki","polka",0,.36,.39);supports("polka","wsporniki","dach",0,.35,.72)
  assert surface("boki_1")=="metal" and surface("polka")=="wood" and len(doc["images"])==3
 else:
  assert len(boxes)==5 and tri==144 and all(close(a,b) for a,b in zip(report["dimensions_m"],(.6,.49,.8)))
  supports("platforma","slupki","blat",2,.345,.30)
  assert close(boxes["ozdoba"][0][1],boxes["blat"][1][1]) and surface("platforma")=="stone" and surface("slupki_2")=="metal" and len(doc["images"])==3
 return report
