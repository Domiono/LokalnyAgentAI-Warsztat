"""Public synthetic self-contained GLB with four genuine shared image aliases."""
import copy,random
from glb_texture_reduce_fixture065 import parse,pack
from glb_map_dedup_fixture068 import model
from material_jobs import png_bytes
from scene_render_fixture066 import verify_bundle
Q="Przygotuj render sceny GLB prop.glb z ukosa swiatlo studyjne"
BAD=Q.replace("prop.glb","wrongmime.glb")
LIMIT=Q.replace("prop.glb","limit.glb")
CORRUPT=Q.replace("prop.glb","corrupt.glb")
def make(n=1024):
 doc,data=parse(model());data+=b"\0"*((-len(data))%4);start=len(data)
 image=png_bytes(n,n,random.Random(69).randbytes(n*n*3),3)
 v=len(doc["bufferViews"]);doc["bufferViews"].append({"buffer":0,"byteOffset":start,"byteLength":len(image)});data+=image
 for a in doc["images"]:a["bufferView"]=v
 source=pack(doc,data)
 wrong=copy.deepcopy(doc);wrong["images"][3]["mimeType"]="image/jpeg"
 excess=copy.deepcopy(doc);excess["images"].append(copy.deepcopy(excess["images"][0]))
 bad=bytearray(data);bad[start+50]^=1
 return {"prop.glb":source,"wrongmime.glb":pack(wrong,data),"limit.glb":pack(excess,data),"corrupt.glb":pack(doc,bytes(bad))}
