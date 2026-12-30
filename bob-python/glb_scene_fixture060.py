import copy,json,struct
# Stored points include an unused extreme vertex. Instance two is rotated/scaled
# with a parent translation. The other scene is intentionally unselected.
DOC={"asset":{"version":"2.0"},"buffers":[{"byteLength":52}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":48},{"buffer":0,"byteOffset":48,"byteLength":3}],
"accessors":[{"bufferView":0,"componentType":5126,"count":4,"type":"VEC3"},{"bufferView":1,"componentType":5121,"count":3,"type":"SCALAR"}],
"meshes":[{"primitives":[{"attributes":{"POSITION":0},"indices":1}]}],
"nodes":[{"translation":[2,1,-1],"children":[1,2]},
 {"mesh":0,"rotation":[0,0,.7071067811865476,.7071067811865476],"scale":[2,1,1]},
 {"mesh":0,"translation":[4,0,0]},
 {"mesh":0,"translation":[100,100,100]}],
"scenes":[{"nodes":[0]},{"nodes":[3]}],"scene":0}
DATA=struct.pack("<12f",0,0,0,1,0,0,0,1,2,900,900,900)+bytes([0,1,2,0])
def fixture(doc=None, data=DATA):
 doc=copy.deepcopy(DOC if doc is None else doc)
 text=json.dumps(doc,separators=(",",":")).encode()
 text+=b" "*((-len(text))%4);data+=b"\x00"*((-len(data))%4)
 return struct.pack("<4sII",b"glTF",2,12+8+len(text)+8+len(data))+struct.pack("<I4s",len(text),b"JSON")+text+struct.pack("<I4s",len(data),b"BIN\0")+data
bad=copy.deepcopy(DOC);bad["nodes"][1]["skin"]=0
FILES={"scene.glb":fixture(),"skinned.glb":fixture(bad)}
