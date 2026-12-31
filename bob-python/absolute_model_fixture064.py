"""Public synthetic test design, no user assets."""
import io,json,struct,zipfile,math
Q="Zbuduj model 3D wedlug wymiarow: box blat 80x50x4 cm na 0/0/70 cm kolor 784c29; box lewy 5x40x70 cm na -32/0/0 cm kolor 333333; box prawy 5x40x70 cm na 32/0/0 cm kolor 333333"
BAD=Q.replace("prawy 5x40x70 cm na 32/0/0","prawy 5x40x70 cm na -32/0/0")
EXPECTED="Utworzyłem własny model 3D: 3 części, kolory: 2, 36 trójkątów."
def verify(data):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"} and z.testzip() is None
  glb=z.read("model.glb");r=json.loads(z.read("recipe.json"));report=json.loads(z.read("report.json"))
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
 assert report["parts"]==3 and report["materials"]==2 and report["triangles"]==36
 assert all(abs(a-b)<1e-6 for a,b in zip(report["dimensions_m"],(.8,.74,.5)))
 assert [p["name"] for p in r["parts"]]==["blat","lewy","prawy"]
 assert [p["material"] for p in r["parts"]]==["rgb_784c29","rgb_333333","rgb_333333"]
 n=struct.unpack_from("<I",glb,12)[0];doc=json.loads(glb[20:20+n]);bin_start=28+n
 assert len(doc["meshes"])==3 and len(doc["materials"])==2 and len(doc["nodes"])==3
 def bounds(i):
  a=doc["accessors"][doc["meshes"][i]["primitives"][0]["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]]
  vals=[struct.unpack_from("<3f",glb,bin_start+v.get("byteOffset",0)+a.get("byteOffset",0)+j*v.get("byteStride",12)) for j in range(a["count"])]
  return [min(p[k] for p in vals) for k in range(3)],[max(p[k] for p in vals) for k in range(3)]
 for i,(lo,hi) in enumerate([((-.4,.7,-.25),(.4,.74,.25)),((-.345,0,-.2),(-.295,.7,.2)),((.295,0,-.2),(.345,.7,.2))]):
  a,b=bounds(i)
  assert all(abs(x-y)<1e-6 for x,y in zip(a,lo)),(i,a,lo)
  assert all(abs(x-y)<1e-6 for x,y in zip(b,hi)),(i,b,hi)
 rgb=doc["materials"][0]["pbrMetallicRoughness"]["baseColorFactor"]
 assert all(abs(c-((v/255+.055)/1.055)**2.4)<1e-7 for c,v in zip(rgb,[0x78,0x4c,0x29]))
 return r
