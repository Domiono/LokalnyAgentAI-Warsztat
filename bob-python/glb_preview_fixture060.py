"""Small actual indexed cube with separate, transformed instances."""
import copy,json,struct
P=[(-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),(-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5)]
I=[0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,3,7,6,3,6,2,0,4,7,0,7,3,1,2,6,1,6,5]
BIN=b"".join(struct.pack("<3f",*p) for p in P)+bytes(I)
DOC={"asset":{"version":"2.0"},"buffers":[{"byteLength":len(BIN)}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":96},{"buffer":0,"byteOffset":96,"byteLength":36}],
"accessors":[{"bufferView":0,"componentType":5126,"count":8,"type":"VEC3"},{"bufferView":1,"componentType":5121,"count":36,"type":"SCALAR"}],
"meshes":[{"primitives":[{"attributes":{"POSITION":0},"indices":1,"mode":4}]}],
"nodes":[{"translation":[2,1,-1],"children":[1,2]},
 {"mesh":0,"scale":[2,.5,1.2]},
 {"mesh":0,"translation":[.32,.75,0],"rotation":[0,.25881904510252074,0,.9659258262890683],"scale":[.6,1,.4]},
 {"mesh":0,"translation":[100,100,100]}],
"scenes":[{"nodes":[0]},{"nodes":[3]}],"scene":0}
def fixture(doc=None,bin=BIN):
 js=json.dumps(DOC if doc is None else doc,separators=(",",":")).encode();js+=b" "*((-len(js))%4);bin+=b"\x00"*((-len(bin))%4)
 return struct.pack("<4sII",b"glTF",2,28+len(js)+len(bin))+struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(bin),b"BIN\0")+bin
bad=copy.deepcopy(DOC);bad["nodes"][1]["skin"]=0
lines=copy.deepcopy(DOC);lines["meshes"][0]["primitives"][0]["mode"]=1
FILES={"model.glb":fixture(),"skinned.glb":fixture(bad),"lines.glb":fixture(lines)}
