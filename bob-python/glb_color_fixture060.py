"""Two local textured/factor rectangles. Synthetic four-color texture."""
import copy,json,struct
from material_jobs import png_bytes
# Two non-indexed quads with a separation. UV orientation: v=0 upper.
data=[]
def face(x0,x1):
 p=[(x0,0,0,0,1),(x1,0,0,1,1),(x1,1,0,1,0),(x0,1,0,0,0)]
 for i in (0,1,2,0,2,3):data.extend(p[i])
face(0,1);face(1.15,1.65)
base=struct.pack("<60f",*data)
tex=png_bytes(2,2,bytes([255,0,0,0,255,0,0,0,255,255,255,0]),3)
BIN=base+tex
DOC={"asset":{"version":"2.0"},"buffers":[{"byteLength":len(BIN)}],
"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":120,"byteStride":20},{"buffer":0,"byteOffset":120,"byteLength":120,"byteStride":20},{"buffer":0,"byteOffset":240,"byteLength":len(tex)}],
"accessors":[{"bufferView":0,"componentType":5126,"count":6,"type":"VEC3"},{"bufferView":0,"byteOffset":12,"componentType":5126,"count":6,"type":"VEC2"},{"bufferView":1,"componentType":5126,"count":6,"type":"VEC3"}],
"meshes":[{"primitives":[{"attributes":{"POSITION":0,"TEXCOORD_0":1},"material":0},{"attributes":{"POSITION":2},"material":1}]}],
"materials":[{"pbrMetallicRoughness":{"baseColorTexture":{"index":0},"baseColorFactor":[1,1,1,1]}},{"pbrMetallicRoughness":{"baseColorFactor":[.05,.4,.8,1]}}],
"textures":[{"source":0,"sampler":0}],"samplers":[{"magFilter":9728,"minFilter":9728,"wrapS":33071,"wrapT":33071}],"images":[{"bufferView":2,"mimeType":"image/png"}],"nodes":[{"mesh":0}],"scenes":[{"nodes":[0]}],"scene":0}
def build(doc=None,bin=BIN):
 js=json.dumps(DOC if doc is None else doc,separators=(",",":")).encode();js+=b" "*((-len(js))%4);bin+=b"\x00"*((-len(bin))%4)
 return struct.pack("<4sII",b"glTF",2,28+len(js)+len(bin))+struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(bin),b"BIN\0")+bin
bad=copy.deepcopy(DOC);bad["materials"][0]["alphaMode"]="BLEND"
uri=copy.deepcopy(DOC);uri["images"][0]={"uri":"https://example.com/image.png"}
FILES={"colors.glb":build(),"alpha.glb":build(bad),"external.glb":build(uri)}
