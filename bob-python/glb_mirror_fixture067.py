"""Asymmetric textured tetrahedron, indexed and nonindexed; explicit reflection verification."""
import copy,io,json,math,struct,zipfile,hashlib
from glb_pbr_bind_fixture065 import parse
from material_jobs import png_bytes
Q="Odbij lustrzanie model GLB asym.glb wzgledem lokalnej plaszczyzny X=0"
Q2=Q.replace("asym.glb","nonindex.glb").replace("X=0","Z=0")
BAD=Q.replace("asym.glb","unsupported.glb")
POS=[(.1,0,.2),(1.2,0,.1),(.3,.7,.2),(.2,.1,.8)]
UV=[(0.,0.),(1.,0.),(0.,1.),(.25,.5)]
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def unit(v):
 n=math.sqrt(dot(v,v));return tuple(x/n for x in v)
CENTER=tuple(sum(p[k] for p in POS)/4 for k in range(3))
NORMAL=[unit(sub(p,CENTER)) for p in POS]
TANGENT=[(*unit(cross(n,(0,1,0) if abs(n[1])<.9 else (1,0,0))),1.) for n in NORMAL]
FACES=[]
for opp in range(4):
 f=[i for i in range(4) if i!=opp]
 if dot(cross(sub(POS[f[1]],POS[f[0]]),sub(POS[f[2]],POS[f[0]])),sub(POS[opp],POS[f[0]]))>0:f[1],f[2]=f[2],f[1]
 FACES+=f
def fixture(indexed=True,unsupported=False):
 doc={"asset":{"version":"2.0"},"buffers":[],"bufferViews":[],"accessors":[],"meshes":[],"nodes":[{"name":"asym","mesh":0,"translation":[.2,.1,.3],"rotation":[0,math.sin(.2),0,math.cos(.2)]}],"scenes":[{"nodes":[0]}],"scene":0,"materials":[{"name":"paint","pbrMetallicRoughness":{"baseColorTexture":{"index":0},"metallicFactor":0.,"roughnessFactor":.5},"normalTexture":{"index":1}}],"textures":[],"images":[]};buf=bytearray()
 def view(data,target=None,stride=None):
  buf.extend(b"\0"*((-len(buf))%4));v={"buffer":0,"byteOffset":len(buf),"byteLength":len(data)}
  if target:v["target"]=target
  if stride:v["byteStride"]=stride
  doc["bufferViews"].append(v);buf.extend(data);return len(doc["bufferViews"])-1
 order=list(range(4)) if indexed else FACES
 payload=b"".join(struct.pack("<12f",*POS[i],*NORMAL[i],*TANGENT[i],*UV[i]) for i in order)
 v=view(payload,34962,48)
 for off,typ in [(0,"VEC3"),(12,"VEC3"),(24,"VEC4"),(40,"VEC2")]:
  a={"bufferView":v,"byteOffset":off,"componentType":5126,"count":len(order),"type":typ}
  if off==0:a.update(min=[min(x[k] for x in POS) for k in range(3)],max=[max(x[k] for x in POS) for k in range(3)])
  doc["accessors"].append(a)
 p={"attributes":{"POSITION":0,"NORMAL":1,"TANGENT":2,"TEXCOORD_0":3},"material":0,"mode":4}
 if indexed:p["indices"]=4;doc["accessors"].append({"bufferView":view(bytes(FACES),34963),"componentType":5121,"count":len(FACES),"type":"SCALAR","min":[0],"max":[3]})
 if unsupported:del p["attributes"]["NORMAL"]
 doc["meshes"].append({"primitives":[p]})
 for pix in (bytes([150,30,20,25,130,30,20,20,150,220,210,120]),bytes([128,128,255])*4):
  doc["images"].append({"mimeType":"image/png","bufferView":view(png_bytes(2,2,pix,3))});doc["textures"].append({"source":len(doc["images"])-1})
 buf.extend(b"\0"*((-len(buf))%4));doc["buffers"]=[{"byteLength":len(buf)}]
 js=json.dumps(doc,separators=(",",":")).encode();js+=b" "*((-len(js))%4)
 return struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(buf),len(js),b"JSON")+js+struct.pack("<I4s",len(buf),b"BIN\0")+buf
FILES={"asym.glb":fixture(),"nonindex.glb":fixture(False),"unsupported.glb":fixture(True,True)}
def expand(doc,bin):
 p=doc["meshes"][0]["primitives"][0];attrs=p["attributes"];count=doc["accessors"][attrs["POSITION"]]["count"]
 if "indices" in p:
  a=doc["accessors"][p["indices"]];v=doc["bufferViews"][a["bufferView"]];step,code={5121:(1,"B"),5123:(2,"H"),5125:(4,"I")}[a["componentType"]]
  order=list(struct.unpack_from("<"+code*a["count"],bin,v.get("byteOffset",0)+a.get("byteOffset",0)))
 else:order=list(range(count))
 result={}
 for name,i in attrs.items():
  a=doc["accessors"][i];v=doc["bufferViews"][a["bufferView"]];w=int(a["type"][-1])*4;s=v.get("byteStride",w);o=v.get("byteOffset",0)+a.get("byteOffset",0)
  result[name]=[bin[o+j*s:o+j*s+w] for j in order]
 return result
def verify(archive,axis=0,indexed=True):
 raw=FILES["asym.glb" if indexed else "nonindex.glb"];old,bin=parse(raw)
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"}
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  result=z.read("model.glb");doc,new=parse(result);r=json.loads(z.read("report.json"))
 assert new[:len(bin)]==bin
 for k in ("nodes","scenes","materials","textures","images"):assert doc[k]==old[k]
 a,b=expand(old,bin),expand(doc,new)
 for name,rows in a.items():
  expected=[]
  for j in range(0,len(rows),3):
   for ix in (j,j+2,j+1):
    q=bytearray(rows[ix])
    if name in ("POSITION","NORMAL","TANGENT"):q[axis*4+3]^=128
    if name=="TANGENT":q[15]^=128
    expected.append(bytes(q))
  assert b[name]==expected,name
 assert r["mirror_plane_local"]=="XYZ"[axis]+"=0" and r["triangles"]==4 and r["indexed_source"]==indexed and r["tangent_sign_flipped"]
 assert r["source_sha256"]==hashlib.sha256(raw).hexdigest() and r["output_sha256"]==hashlib.sha256(result).hexdigest() and r["original_bin_prefix_sha256"]==hashlib.sha256(bin).hexdigest()
 return r
