"""Fresh natural-language source facts corpus for the no-model local goal compiler."""
import io,json,time,zipfile
from pathlib import Path
from scene_host_compiler068 import run_local_goal
CASES=[
 ("bridge","Chciałbym model 3D konstrukcji. Na posadzce szara drewniana płyta o nazwie podstawa, 96x52x5 cm. Na podstawie dwie czarne stalowe płyty o nazwie boki, szerokość 5 cm, głębokość 42 cm, wysokość 42 cm, po lewej i prawej stronie, 3 cm od krawędzi. Na obu częściach boki brązowa drewniana deska o nazwie polka, 96x52x4 cm.",True),
 ("stand","Potrzebuję modelu 3D mebla. Brązowa drewniana deska o nazwie blat, grubość 5 cm, głębokość 62 cm, szerokość 94 cm, spód 72 cm nad ziemią. Pod blatem cztery szare metalowe prostopadłościany, 6x6x72 cm, 4 cm od krawędzi narożników.",True),
 ("ornament","Stwórz model 3D dekoracji. Czerwona kamienna płyta o nazwie talerz, 68x68x4 cm na ziemi. Na niej pięć niebieskich drewnianych stożków, wysokość 14 cm, średnica 8 cm, w okręgu promień 22 cm. Na talerzu biała metalowa kula o średnicy 10 cm.",True),
 ("pockets","Zrób model 3D nietypowego bloczka. Podstawowa bryła: głębokość 50 cm, szerokość 70 cm, wysokość 28 cm. Wytnij wnękę o wysokości 9 cm, szerokości 14 cm, głębokości 18 cm od punktu 27/15/19 cm. Dodaj bryłę 16x28x8 cm od punktu -16/11/0 cm.",True),
 ("tunnel","Chcę model 3D jednego elementu. Bryła początkowa 66x46x30 cm. Wytnij otwór 12x46x10 cm od punktu 25/0/8 cm. Wytnij wnękę 18x16x7 cm od punktu 43/15/23 cm. Dodaj bryłę 15x22x12 cm od punktu 60/12/0 cm.",True),
 ("depthrow","Zamawiam model 3D ekspozytora. Biała drewniana płyta o nazwie platforma 50x84x6 cm na podłodze. Na niej cztery zielone metalowe walce, średnica 10 cm, wysokość 24 cm, w rzędzie wzdłuż głębokości co 18 cm.",True),
 ("ambiguous","Chcę model 3D dekoracji. Szara kamienna płyta o nazwie baza, 80x80x4 cm na ziemi. Na bazie czerwona drewniana płyta o nazwie gora, 40x40x5 cm. Na bazie i na gora postaw czarny walec o średnicy 10 cm i wysokości 12 cm.",False),
 ("overlap","Chcę model 3D wystawy. Biała drewniana płyta o nazwie platforma 50x84x6 cm na podłodze. Na niej cztery zielone metalowe walce, średnica 10 cm, wysokość 24 cm, w rzędzie wzdłuż głębokości co 4 cm.",False),
 ("unclosed","Chcę model 3D bryły. Bryła początkowa 66x46x30 cm. Wytnij wnękę 10x10x10 cm od punktu 25/15/8 cm.",False),
 ("unsupported","Chcę model 3D jednego elementu. Zielona kamienna płyta 50x40x4 cm na ziemi. Na niej czerwony walec o średnicy 6 cm i wysokości 12 cm z wygrawerowanym logo.",False),
 ("mixedmaterial","Chcę model 3D ekspozytora. Biała drewniana metalowa płyta 50x84x6 cm na podłodze. Na niej cztery zielone walce, średnica 10 cm, wysokość 24 cm, w rzędzie wzdłuż głębokości co 18 cm.",False),
]
def main():
 out=Path(".eval-host-fresh");out.mkdir(exist_ok=True);records=[]
 for name,q,want in CASES:
  start=time.monotonic();r=run_local_goal(q);blob=r.pop("archive",None);r.update(case=name,input=q,elapsed_s=round(time.monotonic()-start,3))
  assert (r["status"]=="verified")==want,(name,r)
  if want:
   assert blob and all(s["status"]=="verified" for s in r["results"]) and r["results"][-1]["evidence"]["model_invoked"] is False
   (out/(name+".zip")).write_bytes(blob)
   with zipfile.ZipFile(io.BytesIO(blob)) as z:(out/(name+".glb")).write_bytes(z.read("model.glb"))
  else:assert not blob
  records.append(r);print(name,r["status"],r["elapsed_s"],flush=True)
 (out/"actual.json").write_text(json.dumps(records,ensure_ascii=False,indent=2))
if __name__=="__main__":main()

def verify(blob,name):
 """Actual UI archive independent bounds, geometry counts and material binding."""
 import hashlib,struct,math,collections
 from glb_pbr_bind_fixture065 import parse
 from glb_scene060 import inspect
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  raw=z.read("model.glb");doc,b=parse(raw);report=json.loads(z.read("report.json"))
 tris=[];metrics={};inspect(lambda i,n:raw[i:i+n],len(raw),triangles=tris,metrics=metrics)
 expected={"bridge":(4,48,3,(.96,.51,.52)),"stand":(5,60,2,(.94,.77,.62)),"ornament":(7,780,3,(.68,.18,.68)),"pockets":(1,180,0,(.86,.28,.5)),"tunnel":(1,424,0,(.75,.3,.46)),"depthrow":(5,396,2,(.5,.30,.84))}
 n,t,images,dims=expected[name];assert len(doc["nodes"])==n and len(tris)==t==report["triangles"] and len(doc.get("images",[]))==images
 assert all(abs(a-b)<1e-5 for a,b in zip(metrics["dims"],dims))
 if name in ("pockets","tunnel"):
  edges=collections.Counter();vol=0
  for a,c,e in tris:
   vol+=(a[0]*(c[1]*e[2]-c[2]*e[1])+a[1]*(c[2]*e[0]-c[0]*e[2])+a[2]*(c[0]*e[1]-c[1]*e[0]))/6
   for x,y in ((a,c),(c,e),(e,a)):edges[tuple(sorted((tuple(x),tuple(y))))]+=1
  assert all(v==2 for v in edges.values()) and abs(vol-(.099316 if name=="pockets" else .08592))<1e-7
 else:
  boxes={};mats={}
  for node in doc["nodes"]:
   p=doc["meshes"][node["mesh"]]["primitives"][0];a=doc["accessors"][p["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]];start=v.get("byteOffset",0)+a.get("byteOffset",0);pts=[struct.unpack_from("<3f",b,start+i*v["byteStride"]) for i in range(a["count"])]
   boxes[node["name"]]=[[min(x[k] for x in pts) for k in range(3)],[max(x[k] for x in pts) for k in range(3)]]
   mat=doc["materials"][p["material"]]["pbrMetallicRoughness"];mats[node["name"]]=mat
   if "baseColorTexture" in mat:
    im=doc["images"][doc["textures"][mat["baseColorTexture"]["index"]]["source"]];vv=doc["bufferViews"][im["bufferView"]];off=vv["byteOffset"];assert len(b[off:off+vv["byteLength"]])>20
  close=lambda a,b:abs(a-b)<1e-6
  mid=lambda p,k:(p[0][k]+p[1][k])/2
  if name=="bridge":
   for side in ("boki_1","boki_2"):assert close(abs(mid(boxes[side],0)),.425) and close(boxes[side][1][1],boxes["polka"][0][1]) and close(mats[side]["metallicFactor"],.65)
  elif name=="stand":assert close(boxes["blat"][0][1],.72) and all(close(boxes[f"p2_{i}"][1][1],.72) for i in range(1,5))
  elif name=="ornament":assert all(close(math.hypot(mid(boxes[f"p2_{i}"],0),mid(boxes[f"p2_{i}"],2)),.22) for i in range(1,6))
  else:assert all(close(a,b) for a,b in zip(sorted(mid(boxes[f"p2_{i}"],2) for i in range(1,5)),(-.27,-.09,.09,.27)))
 return {"triangles":t,"dimensions_m":metrics["dims"],"sha256":hashlib.sha256(blob).hexdigest()}
