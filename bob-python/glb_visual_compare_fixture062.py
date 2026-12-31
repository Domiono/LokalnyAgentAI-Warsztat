import copy
from glb_preview_fixture060 import DOC,fixture,FILES as ORIGINAL
a=copy.deepcopy(DOC);a["nodes"]=[{"mesh":0}];a["scenes"]=[{"nodes":[0]}];a["scene"]=0
b=copy.deepcopy(a);b["nodes"][0]["scale"]=[2,2,2]
FILES={"small.glb":fixture(a),"large.glb":fixture(b),"skinned.glb":ORIGINAL["skinned.glb"]}
def verify(raw):
 from png_alpha056 import decode
 w,h,c,p,_,_=decode(raw)
 assert (w,h)==(520,256) and c in (3,4)
 ranges=[]
 for start,end in ((0,256),(264,520)):
  xs=[];ys=[]
  for y in range(h):
   for x in range(start,end):
    off=(y*w+x)*c
    if tuple(p[off:off+3])!=(28,34,41):xs.append(x);ys.append(y)
  ranges.append((max(xs)-min(xs)+1,max(ys)-min(ys)+1))
 assert ranges==[(112,112),(224,224)],ranges
 return ranges
