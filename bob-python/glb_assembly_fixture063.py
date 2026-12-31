import copy,io,json,struct,zipfile,math
from glb_color_fixture060 import DOC,BIN,build,FILES as OLD
from material_jobs import png_bytes
d=copy.deepcopy(DOC);d["nodes"][0]["translation"]=[0,.5,0]
tex=png_bytes(2,2,bytes([20,30,40,50,60,70,80,90,100,110,120,130]),3)
data=BIN[:240]+tex;d["bufferViews"][2]["byteLength"]=len(tex);d["buffers"][0]["byteLength"]=len(data)
FILES={"A.glb":OLD["colors.glb"],"B.glb":build(d,data),"Bad.glb":OLD["external.glb"]}
Q="Polacz modele GLB A.glb i B.glb, drugi przesun 200/0/100 cm"
BAD="Polacz modele GLB A.glb i Bad.glb, drugi przesun 200/0/100 cm"
EXPECTED="8 trójkątów, 4 materiałów, 2 osadzonych obrazów"
def split(raw):
 n=struct.unpack_from("<I",raw,12)[0];return json.loads(raw[20:20+n]),raw[28+n:]
def verify(raw):
 from glb_scene060 import inspect
 from png_alpha056 import decode
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"}
  g=z.read("model.glb");r=json.loads(z.read("report.json"));p=z.read("preview.png")
 a,ab=split(FILES["A.glb"]);b,bb=split(FILES["B.glb"]);doc,bin=split(g)
 assert bin==ab+bb
 assert r["triangles"]==8 and r["materials"]==4 and r["images"]==2 and r["bin_concatenated"] and r["translation_second_m"]==[2,0,1]
 assert doc["scenes"][0]["nodes"]==[1,3] and doc["nodes"][1]["children"]==[0] and doc["nodes"][3]["children"]==[2]
 assert doc["nodes"][2]["mesh"]==1 and doc["nodes"][2]["translation"]==[0,.5,0] and doc["nodes"][3]["translation"]==[2,0,1]
 assert doc["meshes"][1]["primitives"][0]["attributes"]=={"POSITION":3,"TEXCOORD_0":4}
 assert doc["meshes"][1]["primitives"][0]["material"]==2 and doc["materials"][2]["pbrMetallicRoughness"]["baseColorTexture"]["index"]==1
 assert doc["textures"][1]=={"source":1,"sampler":1} and doc["images"][1]["bufferView"]==5
 v=doc["bufferViews"][5];assert bin[v["byteOffset"]:v["byteOffset"]+v["byteLength"]]==tex
 m={};inspect(lambda i,n:g[i:i+n],len(g),metrics=m)
 assert m["triangles"]==8 and all(math.isclose(x,y,abs_tol=1e-6) for x,y in zip(m["dims"],(3.65,1.5,1.0)))
 assert decode(p)[:2]==(256,256)
 return m["dims"]
