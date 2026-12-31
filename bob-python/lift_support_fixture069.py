"""Actual previous-source/model edit, geometry and material comparison, not recipe alone."""
import hashlib,io,json,zipfile,struct
from glb_texture_reduce_fixture065 import parse
from constraint_scene_fixture069 import Q1 as TABLE,Q2 as STAND
RAISE="Podnieś blat do 90 cm i dopasuj wszystkie nogi do podłogi"
LOWER="Obniż półkę do 45 cm, skróć podpory, zachowaj grubość"
AGAIN="Podnieś półkę o 8 cm i wydłuż podpory"
BAD="Podnieś blat do 5 cm i wydłuż podpory"
BADFLOOR="Podnieś półkę o 8 cm i wydłuż podpory do podłogi"
SHARED="Zbuduj model 3D według wymiarów: box podstawa 80x60x30 cm na 0/0/0 cm kolor #784c29; box lewy 20x20x10 cm na -20/0/30 cm kolor #333333; box prawy 20x20x10 cm na 20/0/30 cm kolor #333333"
BADSHARED="Podnieś lewy do 50 cm i dopasuj podpory"
def contents(archive):
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"}
  recipe=json.loads(z.read("recipe.json"));raw=z.read("model.glb");doc,b=parse(raw)
 parts={}
 for node in doc["nodes"]:
  p=doc["meshes"][node["mesh"]]["primitives"][0];a=doc["accessors"][p["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]];s=v.get("byteOffset",0)+a.get("byteOffset",0)
  xyz=[struct.unpack_from("<3f",b,s+j*v["byteStride"]) for j in range(a["count"])]
  lo=[min(x[i] for x in xyz) for i in range(3)];hi=[max(x[i] for x in xyz) for i in range(3)]
  pbr=doc["materials"][p["material"]]["pbrMetallicRoughness"];t=None
  if "baseColorTexture" in pbr:
   im=doc["images"][doc["textures"][pbr["baseColorTexture"]["index"]]["source"]];view=doc["bufferViews"][im["bufferView"]];t=hashlib.sha256(b[view["byteOffset"]:view["byteOffset"]+view["byteLength"]]).hexdigest()
  parts[node["name"]]=(lo,hi,pbr,t)
 return recipe,parts,raw
def verify(before,after,case):
 ar,a,araw=contents(before);br,b,braw=contents(after);assert braw!=araw and ar["materials"]==br["materials"] and set(a)==set(b)
 assert a.keys()==b.keys()
 if case=="raise":parents={n for n in a if n.startswith("noga_")};moved={"blat"};delta=.15;oldtop=.75;newtop=.90;target="blat"
 elif case=="lower":parents={"boki_1","boki_2"};moved={"polka","ozdoba"};delta=-.08;oldtop=.53;newtop=.45;target="polka"
 else:parents={"boki_1","boki_2"};moved={"polka","ozdoba"};delta=.08;oldtop=.45;newtop=.53;target="polka"
 def eq(x,y):return abs(x-y)<1e-5
 for n,x in a.items():
  y=b[n];assert x[2:]==y[2:],n # actual texture bytes and PBR values unchanged
  assert all(eq(x[j][k],y[j][k]) for j in (0,1) for k in (0,2))
  if n in parents:assert eq(x[0][1],y[0][1]) and eq(x[1][1]+delta,y[1][1])
  elif n in moved:assert all(eq(x[j][1]+delta,y[j][1]) for j in (0,1))
  else:assert x==y
 assert eq(a[target][1][1],oldtop) and eq(b[target][1][1],newtop)
 for n in parents:assert eq(b[n][1][1],b[target][0][1])
 if "ozdoba" in moved:assert eq(b["ozdoba"][0][1],b[target][1][1])
 return {"target":target,"old":oldtop,"new":newtop,"supports":sorted(parents),"moved":sorted(moved),"artifact_sha256":hashlib.sha256(after).hexdigest()}
