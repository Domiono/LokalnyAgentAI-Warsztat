"""Named arbitrary assembly revision independent geometry/texture verification."""
import io,json,struct,zipfile,hashlib
from glb_pbr_bind_fixture065 import parse
from bridge_layout_fixture067 import Q as BRIDGE
BASE="Zrob model 3d stojaka. Podstawa to szara drewniana plyta o wymiarach 80x60x4 cm, na ziemi. Na podstawie postaw czerwony metalowy prostopadloscian o nazwie slupek, o wymiarach 20x20x35 cm. Na nim poloz brazowa drewniana plyte o nazwie polka, o wymiarach 15x15x3 cm. Na polce postaw niebieski metalowy walec o nazwie ozdoba, o srednicy 8 cm i wysokosci 10 cm."
HEIGHT="Zmien wysokosc czesci slupek na 45 cm"
MOVE="Przesun czesc slupek o 10 cm w prawo"
BAD="Przesun czesc slupek o 45 cm w prawo"
BRIDGE_BAD="Zmien wysokosc czesci boki_1 na 40 cm"
STALE="Zmien wysokosc czesci slupek na 40 cm"
SECOND="Zbuduj model 3d wedlug wymiarow: box podstawa 100x60x4 cm na 0/0/0 cm kolor #784c29; box stojak 20x20x30 cm na -25/0/4 cm kolor #333333; box tablica 15x15x10 cm na -25/0/34 cm kolor #443399; walec drugi 10x10x15 cm na 25/0/4 cm kolor #993333"
SECOND_EDIT="Przesun element stojak o 5 cm w lewo"
def load(blob):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"}
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  raw=z.read("model.glb");doc,b=parse(raw);recipe=json.loads(z.read("recipe.json"));report=json.loads(z.read("report.json"))
 pts={};textures={}
 for node in doc["nodes"]:
  p=doc["meshes"][node["mesh"]]["primitives"][0];a=doc["accessors"][p["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]];start=v.get("byteOffset",0)+a.get("byteOffset",0);pts[node["name"]]=[struct.unpack_from("<3f",b,start+i*v["byteStride"]) for i in range(a["count"])]
  mat=doc["materials"][p["material"]];slot=mat["pbrMetallicRoughness"].get("baseColorTexture");digest=None
  if slot is not None:
   im=doc["images"][doc["textures"][slot["index"]]["source"]];view=doc["bufferViews"][im["bufferView"]];off=view["byteOffset"];digest=hashlib.sha256(b[off:off+view["byteLength"]]).hexdigest()
  textures[node["name"]]=(mat,digest)
 return recipe,report,pts,textures,raw
def verify(old,new,mode):
 a,ar,ap,at,_=load(old);b,br,bp,bt,_=load(new)
 assert a["materials"]==b["materials"] and at==bt and ar["triangles"]==br["triangles"] and set(ap)==set(bp)
 pa={p["name"]:p for p in a["parts"]};pb={p["name"]:p for p in b["parts"]}
 assert set(pa)==set(pb)
 for name in pa:
  assert len(ap[name])==len(bp[name])
  if mode=="height":
   if name=="podstawa":assert ap[name]==bp[name] and pa[name]==pb[name]
   elif name=="slupek":
    assert abs(pb[name]["size"][2]-.45)<1e-8
    for v,w in zip(ap[name],bp[name]):
     assert abs(v[0]-w[0])<1e-6 and abs(v[2]-w[2])<1e-6 and abs(w[1]-(.04+(v[1]-.04)*45/35))<1e-6
   else:
    for v,w in zip(ap[name],bp[name]):assert abs(v[0]-w[0])<1e-6 and abs(v[2]-w[2])<1e-6 and abs(w[1]-v[1]-.1)<1e-6
  else:
   movers={"slupek","polka","ozdoba"} if mode=="move" else {"stojak","tablica"};dx=.1 if mode=="move" else -.05
   for v,w in zip(ap[name],bp[name]):assert abs(w[0]-v[0]-(dx if name in movers else 0))<1e-6 and abs(w[1]-v[1])<1e-6 and abs(w[2]-v[2])<1e-6
   if name not in movers:assert pa[name]==pb[name] and ap[name]==bp[name]
 # Independently check the flat stack contact in GLB Y-up coordinates.
 pairs=[("podstawa","slupek"),("slupek","polka"),("polka","ozdoba")] if mode!="second" else [("podstawa","stojak"),("stojak","tablica"),("podstawa","drugi")]
 for low,high in pairs:assert abs(max(x[1] for x in bp[low])-min(x[1] for x in bp[high]))<1e-6
 return br
