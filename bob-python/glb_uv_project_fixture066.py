import io,json,struct,zipfile
Q="Utworz plaskie UV dla GLB panel.glb na plaszczyznie XZ"
BAD=Q.replace("XZ","XY")
def fixture():
 p=[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1),(500,0,500)];indices=[0,2,1,0,3,2]
 b=struct.pack("<15f",*(v for a in p for v in a))+struct.pack("<6H",*indices)
 doc={"asset":{"version":"2.0"},"buffers":[{"byteLength":len(b)}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":60},{"buffer":0,"byteOffset":60,"byteLength":12}],"accessors":[{"bufferView":0,"componentType":5126,"count":5,"type":"VEC3","min":[-1,0,-1],"max":[500,0,500]},{"bufferView":1,"componentType":5123,"count":6,"type":"SCALAR"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0},"indices":1}]}],"nodes":[{"translation":[2,1,-1],"children":[1]},{"mesh":0}],"scenes":[{"nodes":[0]}],"scene":0}
 j=json.dumps(doc,separators=(",",":")).encode();j+=b" "*((-len(j))%4);return struct.pack("<4sIII4s",b"glTF",2,28+len(j)+len(b),len(j),b"JSON")+j+struct.pack("<I4s",len(b),b"BIN\0")+b
FILES={"panel.glb":fixture()}
def parse(raw):
 L=struct.unpack_from("<I",raw,12)[0];return json.loads(raw[20:20+L]),raw[28+L:]
def verify(data):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","report.json"}
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  raw=z.read("model.glb");r=json.loads(z.read("report.json"))
 old,b=parse(FILES["panel.glb"]);new,a=parse(raw);assert a[:len(b)]==b
 assert new["nodes"]==old["nodes"] and new["scenes"]==old["scenes"]
 assert new["accessors"][:2]==old["accessors"] and new["bufferViews"][:2]==old["bufferViews"]
 assert new["meshes"][0]["primitives"][0]["attributes"]=={"POSITION":0,"TEXCOORD_0":2}
 assert new["accessors"][2]=={"bufferView":2,"componentType":5126,"count":5,"type":"VEC2"}
 assert list(struct.iter_unpack("<2f",a[len(b):]))==[(0,0),(1,0),(1,1),(0,1),(1,1)]
 assert r["projection_bounds"]==[[-1,-1],[1,1]] and r["uv_count"]==5 and r["triangles"]==2
 assert r["uv_byte_offset"]==len(b) and r["bin_prefix_unchanged"] is True
 return r
