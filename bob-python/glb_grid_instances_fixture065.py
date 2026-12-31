"""Public synthetic transformed model, independent instance structure checks."""
import io,json,struct,zipfile,math
from sketch_glb060 import build
Q="Rozstaw model GLB prop.glb w siatce 3x2 odstep 100x150 cm"
BAD=Q.replace("100x150","10x10")
def parse(raw):
 magic,v,l,n,t=struct.unpack_from("<4sIII4s",raw);assert (magic,v,l,t)==(b"glTF",2,len(raw),b"JSON")
 d=json.loads(raw[20:20+n]);size,k=struct.unpack_from("<I4s",raw,20+n);assert k==b"BIN\0" and size==len(raw)-28-n
 return d,raw[20+n:]
def pack(d,b):
 j=json.dumps(d,separators=(",",":")).encode();j+=b" "*((-len(j))%4);return struct.pack("<4sIII4s",b"glTF",2,20+len(j)+len(b),len(j),b"JSON")+j+b
def fixture():
 mats=[{"id":"wood","color":[.31,.16,.07],"roughness":.7,"metallic":0.,"texture":"wood"},{"id":"other","color":[.3,.3,.3],"roughness":.7,"metallic":0.,"texture":"solid"}]
 parts=[{"name":"plate","shape":"box","position":[0,0,.2],"size":[.6,.4,.4],"rotation":[0.,0.,0.],"material":"wood","bevel":0.},{"name":"back","shape":"box","position":[.4,0,.2],"size":[.2,.4,.4],"rotation":[0.,0.,0.],"material":"other","bevel":0.}]
 prop=build({"name":"prop","materials":mats,"parts":parts});d,b=parse(prop)
 d["nodes"].append({"name":"transformed group","children":d["scenes"][0]["nodes"],"translation":[1,.2,-.5],"rotation":[0,math.sqrt(.5),0,math.sqrt(.5)],"scale":[1.2,1,1]})
 d["scenes"][0]["nodes"]=[2];return pack(d,b)
def verify(archive,raw=None):
 raw=fixture() if raw is None else raw
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","report.json"} and z.testzip() is None
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  report=json.loads(z.read("report.json"));old,ob=parse(raw);new,nb=parse(z.read("model.glb"))
 assert ob==nb
 for k in ("accessors","bufferViews","buffers","meshes","materials","textures","images"):assert old.get(k)==new.get(k),k
 assert len(new["nodes"])==24 and len(new["scenes"][0]["nodes"])==6 and len(new["meshes"])==2 and len(new["images"])==1
 visited=set()
 for number,i in enumerate(new["scenes"][0]["nodes"]):
  row,col=divmod(number,3);wrapper=new["nodes"][i]
  assert all(abs(a-b)<1e-6 for a,b in zip(wrapper["translation"],(col-2,-.2,row*1.5-.13)))
  assert wrapper["translation"]==report["translations"][number];assert i not in visited;visited.add(i)
  assert len(wrapper["children"])==1;group_i=wrapper["children"][0];assert group_i not in visited;visited.add(group_i)
  group=new["nodes"][group_i]
  for k in ("translation","rotation","scale"):assert group[k]==old["nodes"][2][k]
  assert len(group["children"])==2
  for index,child_i in enumerate(group["children"]):
   assert child_i not in visited;visited.add(child_i)
   assert new["nodes"][child_i]["mesh"]==index
 assert len(visited)==24
 assert report["copies"]==6 and report["triangles_source"]==24 and report["triangles_grid"]==144
 assert all(abs(a-b)<1e-6 for a,b in zip(report["dimensions_m"],(2.4,.4,2.46)))
 assert report["bin_unchanged"] is True and report["mesh_count"]==2
 return report
