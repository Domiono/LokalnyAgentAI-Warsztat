"""Synthetic independent assembly geometry evidence, no user assets."""
import io,json,struct,zipfile,math
Q="Zbuduj model 3D z czesci: niebieska bryla podstawa 50x40x5 cm na ziemi; czerwony walec kolumna 20x20x35 cm na srodku czesci podstawa; zolta kula ozdoba 15x15x15 cm na czesci kolumna; czarna bryla stopien 10x20x5 cm przed czesci podstawa"
BAD=Q.replace("15x15x15","45x45x15")
EXPECTED="Utworzyłem własny szkic z 4 części"
def verify(data):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"} and z.testzip() is None
  glb=z.read("model.glb");r=json.loads(z.read("recipe.json"));report=json.loads(z.read("report.json"))
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
 assert report["parts"]==4 and report["materials"]==4 and report["triangles"]==648
 assert all(abs(a-b)<1e-6 for a,b in zip(report["dimensions_m"],(.5,.55,.6)))
 assert [p["name"] for p in r["parts"]]==["podstawa","kolumna","ozdoba","stopien"]
 assert [p["material"] for p in r["parts"]]==["rgb_285bb8","rgb_bb3030","rgb_dbb52c","rgb_171717"]
 n=struct.unpack_from("<I",glb,12)[0];doc=json.loads(glb[20:20+n]);bin_start=28+n
 assert len(doc["meshes"])==4 and len(doc["materials"])==4 and len(doc["nodes"])==4
 def bounds(i):
  a=doc["accessors"][doc["meshes"][i]["primitives"][0]["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]]
  vals=[struct.unpack_from("<3f",glb,bin_start+v.get("byteOffset",0)+a.get("byteOffset",0)+j*v.get("byteStride",12)) for j in range(a["count"])]
  return [min(p[k] for p in vals) for k in range(3)],[max(p[k] for p in vals) for k in range(3)]
 for i,(lo,hi) in enumerate([((-.25,0,-.2),(.25,.05,.2)),((-.1,.05,-.1),(.1,.4,.1)),((-.075,.4,-.075),(.075,.55,.075)),((-.05,0,.2),(.05,.05,.4))]):
  a,b=bounds(i)
  assert all(abs(x-y)<1e-6 for x,y in zip(a,lo)),(i,a,lo)
  assert all(abs(x-y)<1e-6 for x,y in zip(b,hi)),(i,b,hi)
 rgb=doc["materials"][0]["pbrMetallicRoughness"]["baseColorFactor"]
 assert all(abs(c-((v/255+.055)/1.055)**2.4)<1e-7 for c,v in zip(rgb,[0x28,0x5b,0xb8]))
 return r
