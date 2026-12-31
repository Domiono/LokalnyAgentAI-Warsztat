import io,json,struct,zipfile
Q="Zbuduj model 3D wedlug wymiarow: box baza 40x40x5 cm na 0/0/0 cm kolor 888888; box kolumna 20x20x35 cm na 0/0/5 cm kolor 333333; box glowica 15x15x10 cm na 0/0/40 cm kolor 5599aa; box ozdoba 8x8x8 cm na 0/0/50 cm kolor aa9933; box boczny 8x8x8 cm na 30/0/0 cm kolor 884422"
EDIT="Zmien wysokosc czesci kolumna szkicu 3D na 55 cm wraz z podpartymi czesciami"
BAD=EDIT.replace("55 cm","400 cm")
EXPECTED="Zmieniłem wysokość części kolumna i przesunąłem 2 podpartych części"
def verify(data,edited=True):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"}
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  raw=z.read("model.glb");r=json.loads(z.read("recipe.json"));report=json.loads(z.read("report.json"))
 assert report["parts"]==5 and report["triangles"]==60
 assert abs(report["dimensions_m"][1]-(.78 if edited else .58))<1e-6
 L=struct.unpack_from("<I",raw,12)[0];doc=json.loads(raw[20:20+L]);b=28+L
 zmin=[0,.05,.6 if edited else .4,.7 if edited else .5,0]
 zmax=[.05,.6 if edited else .4,.7 if edited else .5,.78 if edited else .58,.08]
 for i,p in enumerate(r["parts"]):
  a=doc["accessors"][doc["meshes"][i]["primitives"][0]["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]]
  vals=[struct.unpack_from("<3f",raw,b+v.get("byteOffset",0)+a.get("byteOffset",0)+j*v.get("byteStride",12)) for j in range(a["count"])]
  assert abs(min(p[1] for p in vals)-zmin[i])<1e-6 and abs(max(p[1] for p in vals)-zmax[i])<1e-6
 assert [p["name"] for p in r["parts"]]==["baza","kolumna","glowica","ozdoba","boczny"]
 return r
def unchanged(old,new):
 assert old["materials"]==new["materials"] and old["parts"][0]==new["parts"][0] and old["parts"][4]==new["parts"][4]
 for i in (2,3):
  assert old["parts"][i]["size"]==new["parts"][i]["size"] and old["parts"][i]["position"][:2]==new["parts"][i]["position"][:2]
  assert abs(new["parts"][i]["position"][2]-old["parts"][i]["position"][2]-.2)<1e-7
