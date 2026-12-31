import copy,io,json,struct,zipfile,hashlib
from glb_pbr_bind_fixture065 import fixtures,parse
from glb_pbr_bind065 import bind
Q="Ustaw material paint w GLB prop.glb: chropowatosc 25% i metalicznosc 80%"
BAD=Q.replace("material paint","material missing")
def build(doc,bin):
 js=json.dumps(doc,separators=(",",":")).encode();js+=b" "*((-len(js))%4)
 return struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(bin),len(js),b"JSON")+js+struct.pack("<I4s",len(bin),b"BIN\0")+bin
def files():
 f=fixtures();raw,_,_=bind(f["prop.glb"],[f[x] for x in ("color.png","normal.png","orm.png")],"paint")
 doc,bin=parse(raw);dup=copy.deepcopy(doc);dup["materials"][1]["name"]="paint"
 return {"prop.glb":raw,"duplicate.glb":build(dup,bin)}
def verify(archive,source=None):
 source=files()["prop.glb"] if source is None else source
 orig,raw=parse(source)
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","report.json"} and z.testzip() is None
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  result=z.read("model.glb");doc,new=parse(result);r=json.loads(z.read("report.json"))
 assert raw==new
 p=orig["materials"][0]["pbrMetallicRoughness"];assert p["roughnessFactor"]==p["metallicFactor"]==1
 p["roughnessFactor"],p["metallicFactor"]=.25,.8
 assert doc==orig
 assert r["before_factors"]==[1,1] and r["after_factors"]==[.25,.8] and r["orm_preserved"] and r["triangles"]==24 and r["visible_primitives"]==1
 assert hashlib.sha256(source).hexdigest()==r["source_sha256"]
 assert hashlib.sha256(result).hexdigest()==r["output_sha256"]
 assert hashlib.sha256(raw).hexdigest()==r["bin_sha256"]
 return r
FILES=files()
