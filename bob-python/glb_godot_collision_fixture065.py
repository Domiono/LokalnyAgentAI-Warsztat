import io,json,struct,zipfile,math,hashlib,re
Q="Utworz statyczna kolizje Godot z GLB prop.glb"
BAD=Q.replace("prop.glb","skinned.glb")
# Two panels on the same plane, deliberate doorway between them; yaw and translate.
POINTS=[(-2,0,0),(-1,0,0),(-1,2,0),(-2,2,0),(1,0,0),(2,0,0),(2,2,0),(1,2,0)]
INDICES=[0,1,2,0,2,3,4,5,6,4,6,7]
def fixture(bad=False):
 b=struct.pack("<24f",*(v for p in POINTS for v in p))+bytes(INDICES)
 doc={"asset":{"version":"2.0"},"buffers":[{"byteLength":len(b)}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":96},{"buffer":0,"byteOffset":96,"byteLength":12}],"accessors":[{"bufferView":0,"componentType":5126,"count":8,"type":"VEC3","min":[-2,0,0],"max":[2,2,0]},{"bufferView":1,"componentType":5121,"count":12,"type":"SCALAR"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0},"indices":1}]}],"nodes":[{"translation":[2,1,-1],"children":[1]},{"mesh":0,"rotation":[0,math.sqrt(.5),0,math.sqrt(.5)],"scale":[1.2,1,1]}],"scenes":[{"nodes":[0]}],"scene":0}
 if bad:doc["nodes"][1]["skin"]=0
 j=json.dumps(doc,separators=(",",":")).encode();j+=b" "*((-len(j))%4);return struct.pack("<4sIII4s",b"glTF",2,28+len(j)+len(b),len(j),b"JSON")+j+struct.pack("<I4s",len(b),b"BIN\0")+b
FILES={"prop.glb":fixture(),"skinned.glb":fixture(True)}
def verify(data):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert set(z.namelist())=={"collision.tscn","preview.png","report.json"}
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  t=z.read("collision.tscn").decode();r=json.loads(z.read("report.json"))
 assert 'type="StaticBody3D"' in t and 'type="ConcavePolygonShape3D"' in t and 'backface_collision = true' in t and 'type="CollisionShape3D"' in t and 'ext_resource' not in t
 a=[float(v) for v in re.search(r'data = PackedVector3Array\(([^)]*)\)',t)[1].split(", ")]
 expected=[]
 for i in range(0,len(INDICES),3):
  for j in (INDICES[i],INDICES[i+2],INDICES[i+1]):
   x,y,z=POINTS[j];expected.extend((2,1+y,-1-x*1.2))
 assert len(a)==len(expected) and all(abs(x-y)<1e-6 for x,y in zip(a,expected))
 assert r["triangles"]==4 and r["source_sha256"]==hashlib.sha256(FILES["prop.glb"]).hexdigest() and r["static_only"] and r["backface_collision"]
 return r
