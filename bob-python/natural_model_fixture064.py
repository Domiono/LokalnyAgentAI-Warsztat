import io,json,struct,zipfile,math
from absolute_model_fixture064 import verify as first_verify
Q="Zrob mi prosty stolik. Brazowy blat 80 na 50 cm, gruby na 4 cm. Spod blatu 70 cm od podlogi. Zamiast nog daj po bokach dwie ciemne plyty, kazda 5 cm grubosci i 40 cm glebokosci."
EDIT="Poszerz sam blat do 90 cm. Reszte zostaw."
BAD=Q+" Dodaj szuflade."
def data(raw):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"}
  g=z.read("model.glb");r=json.loads(z.read("recipe.json"));meta=json.loads(z.read("report.json"))
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
 n=struct.unpack_from("<I",g,12)[0];doc=json.loads(g[20:20+n]);start=28+n
 def vertices(i):
  a=doc["accessors"][doc["meshes"][i]["primitives"][0]["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]]
  return [struct.unpack_from("<3f",g,start+v.get("byteOffset",0)+a.get("byteOffset",0)+j*v.get("byteStride",12)) for j in range(a["count"])]
 return r,meta,doc,[vertices(i) for i in range(3)]
def verify(before,after):
 first_verify(before);a,ma,da,va=data(before);b,mb,db,vb=data(after)
 assert a["name"]==b["name"]=="opis_blatu_na_plytach"
 assert a["materials"]==b["materials"] and da["materials"]==db["materials"]
 assert a["parts"][1:]==b["parts"][1:] and va[1:]==vb[1:]
 assert a["parts"][0]["size"]==[.8,.5,.04] and b["parts"][0]["size"]==[.9,.5,.04]
 assert a["parts"][0]["position"]==b["parts"][0]["position"]
 for axis,w in enumerate((.9,.74,.5)):assert abs(mb["dimensions_m"][axis]-w)<1e-6
 assert mb["triangles"]==36 and mb["parts"]==3
 assert all(abs(min(p[k] for p in vb[0])-v)<1e-6 for k,v in enumerate((-.45,.7,-.25)))
 assert all(abs(max(p[k] for p in vb[0])-v)<1e-6 for k,v in enumerate((.45,.74,.25)))
 return mb["dimensions_m"]
