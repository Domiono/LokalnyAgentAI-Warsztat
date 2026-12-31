from pbr_project_fixture062 import png
from png_alpha056 import decode
PIXELS=bytes((30*x+7*y+11*k)%256 for y in range(8) for x in range(8) for k in range(3))
FILES={"texture.png":png(8,8,3,PIXELS),"alpha.png":png(8,8,4,bytes([0,0,0,128]*64))}
def verify(raw):
 w,h,c,p,_,_=decode(raw);assert (w,h,c)==(8,8,3)
 assert p[:w*c]==p[-w*c:]
 for y in range(h):assert p[(y*w)*c:(y*w+1)*c]==p[(y*w+w-1)*c:(y*w+w)*c]
 for y in range(2,6):assert p[(y*w+2)*c:(y*w+6)*c]==PIXELS[(y*w+2)*c:(y*w+6)*c]
 assert p!=PIXELS
 return p
