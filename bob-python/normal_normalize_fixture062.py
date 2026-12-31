from pbr_project_fixture062 import png
from png_alpha056 import decode
import math
PIXELS=bytes([255,255,255,255,128,128,191,128,128,128,128,255,0,10,20,0,128,128,0,255,128,128,255,255])
NORMAL=png(3,2,4,PIXELS)
FILES={"normal.png":NORMAL,"bad.png":NORMAL[:-12]}
def verify(result):
 w,h,c,p,_,_=decode(result)
 assert (w,h,c)==(3,2,4)
 assert p[3::4]==PIXELS[3::4]
 assert p[8:16]==PIXELS[8:16]
 for i in (0,4,16,20):
  a=[2*PIXELS[i+k]-255 for k in range(3)]; b=[2*p[i+k]-255 for k in range(3)]
  n=math.sqrt(sum(v*v for v in b))
  assert .99<=n/255<=1.01
  assert sum(x*y for x,y in zip(a,b))/(math.sqrt(sum(v*v for v in a))*n)>.999
 return p
