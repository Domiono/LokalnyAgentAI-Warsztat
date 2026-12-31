import copy,io,json,struct,zipfile,math
from glb_preview_fixture060 import DOC,fixture,FILES as ORIGINAL
d=copy.deepcopy(DOC);d["nodes"]=[{"mesh":0,"translation":[2,1,-1],"scale":[2,1,.5]}]
d["scenes"]=[{"nodes":[0]}];d["scene"]=0
# Keep material metadata in the fixture; unchanged BIN and document checked.
d["materials"]=[{"pbrMetallicRoughness":{"baseColorFactor":[.2,.3,.4,1]}}];d["meshes"][0]["primitives"][0]["material"]=0
FILES={"model.glb":fixture(d),"skinned.glb":ORIGINAL["skinned.glb"]}
def split(v):
 n=struct.unpack_from("<I",v,12)[0];return json.loads(v[20:20+n]),v[20+n:]
def verify(archive):
 from glb_scene060 import inspect
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","report.json"} and z.testzip() is None
  new=z.read("model.glb");report=json.loads(z.read("report.json"))
  a,ab=split(FILES["model.glb"]);b,bb=split(new)
  assert ab==bb
  assert b["nodes"][:-1]==a["nodes"]
  wrapper=b["nodes"][-1]
  assert wrapper["scale"]==[1.8]*3 and wrapper["translation"]==[0,-.9,0] and wrapper["children"]==[0]
  assert b["scenes"][0]["nodes"]==[1]
  b["nodes"].pop();b["scenes"][0]["nodes"]=[0]
  assert a==b
  metrics={};inspect(lambda i,n:new[i:i+n],len(new),metrics=metrics)
  assert all(math.isclose(x,y,abs_tol=1e-8) for x,y in zip(metrics["dims"],[3.6,1.8,.9]))
  assert math.isclose(metrics["lo"][1],0,abs_tol=1e-8) and report["bin_unchanged"] is True and metrics["triangles"]==12
  from png_alpha056 import decode
  assert decode(z.read("preview.png"))[:2]==(256,256)
  return metrics["dims"],metrics["lo"][1]
