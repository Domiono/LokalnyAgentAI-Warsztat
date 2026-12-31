"""Public synthetic textured boxes and exact expanded corner verification."""
import io,json,struct,zipfile
from sketch_glb060 import build
Q="Zindeksuj bezstratnie wierzcholki GLB prop.glb"
BAD="Zindeksuj bezstratnie wierzcholki GLB skin.glb"
def parse(raw):
 magic,v,l,n,t=struct.unpack_from("<4sIII4s",raw);assert (magic,v,l,t)==(b"glTF",2,len(raw),b"JSON")
 d=json.loads(raw[20:20+n]);size,k=struct.unpack_from("<I4s",raw,20+n);assert k==b"BIN\0" and size==len(raw)-28-n
 return d,raw[28+n:]
def pack(d,b):
 j=json.dumps(d,separators=(",",":")).encode();j+=b" "*((-len(j))%4);return struct.pack("<4sIII4s",b"glTF",2,28+len(j)+len(b),len(j),b"JSON")+j+struct.pack("<I4s",len(b),b"BIN\0")+b
def fixtures():
 mats=[{"id":"wood","color":[.31,.16,.07],"roughness":.7,"metallic":0.,"texture":"wood"},{"id":"other","color":[.3,.3,.3],"roughness":.7,"metallic":0.,"texture":"solid"}]
 parts=[{"name":"plate","shape":"box","position":[0,0,.2],"size":[.6,.4,.4],"rotation":[0.,0.,0.],"material":"wood","bevel":0.},{"name":"back","shape":"box","position":[.4,0,.2],"size":[.2,.4,.4],"rotation":[0.,0.,0.],"material":"other","bevel":0.}]
 prop=build({"name":"prop","materials":mats,"parts":parts});d,b=parse(prop);d["skins"]=[]
 return {"prop.glb":prop,"skin.glb":pack(d,b)}
def values(doc,data,a,index):
 a=doc["accessors"][a];v=doc["bufferViews"][a["bufferView"]];width={"VEC2":8,"VEC3":12,"VEC4":16}[a["type"]]
 offset=v.get("byteOffset",0)+a.get("byteOffset",0)+index*v.get("byteStride",width)
 return data[offset:offset+width]
def verify(archive,raw=None):
 raw=fixtures()["prop.glb"] if raw is None else raw
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert set(z.namelist())=={"model.glb","report.json","preview.png"} and z.testzip() is None
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  result=z.read("model.glb");report=json.loads(z.read("report.json"))
 old,ob=parse(raw);new,nb=parse(result)
 for k in ("nodes","scenes","textures","materials","images"):assert old[k]==new[k],k
 for im in old["images"]:
  i=im["bufferView"];a,b=old["bufferViews"][i],new["bufferViews"][i];x,y=a["byteOffset"],b["byteOffset"];n=a["byteLength"]
  assert b["byteLength"]==n and ob[x:x+n]==nb[y:y+n]
 for om,nm in zip(old["meshes"],new["meshes"]):
  p,q=om["primitives"][0],nm["primitives"][0]
  assert p["attributes"]==q["attributes"] and p["material"]==q["material"] and "indices" not in p
  a=new["accessors"][q["indices"]];v=new["bufferViews"][a["bufferView"]]
  assert a["componentType"]==5123 and a["count"]==36
  indexes=struct.unpack_from("<36H",nb,v["byteOffset"])
  assert min(indexes)==0 and max(indexes)==23 and len(set(indexes))==24
  # Each expanded corner, including normals and UV seams, is bit identical.
  for name,i in p["attributes"].items():
   assert old["accessors"][i]["count"]==36 and new["accessors"][i]["count"]==24
   assert all(values(old,ob,i,j)==values(new,nb,i,k) for j,k in enumerate(indexes)),name
 assert report["vertices_before"]==72 and report["vertices_after"]==48 and report["vertex_bytes_before"]==2304 and report["vertices_indices_bytes_after"]==1680
 assert report["file_before"]==len(raw) and report["file_after"]==len(result)<len(raw) and report["triangles"]==24
 return report
