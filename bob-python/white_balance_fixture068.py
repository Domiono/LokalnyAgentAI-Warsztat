"""Known-neutral patch and controlled color casts, not a claim of blind scene recovery."""
import math,struct,zlib
from png_alpha056 import decode
from texture_light068 import LUT,encode
from white_balance068 import W
WIDTH=128
def png(data,c,w=WIDTH,h=WIDTH):
 def chunk(t,x):return struct.pack(">I",len(x))+t+x+struct.pack(">I",zlib.crc32(t+x)&0xffffffff)
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2 if c==3 else 6,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(b"\0"+data[y*w*c:(y+1)*w*c] for y in range(h)),6))+chunk(b"IEND",b"")
def cast(p,c,variant):
 gains=(1.34,.99,.73) if variant else (.73,1.02,1.34);mean=sum(a*b for a,b in zip(W,gains));gains=[v/mean for v in gains];q=bytearray(p)
 for i in range(0,len(p),c):
  for k in range(3):q[i+k]=encode(LUT[p[i+k]]*gains[k])
 return q
def fixture(variant,c,w=WIDTH):
 p=bytearray()
 for y in range(w):
  for x in range(w):
   v=(120,120,120) if 8<=x<48 and 8<=y<48 else (90,150,180) if x<w//2 else (170,90,75)
   r=round(4*math.sin(y*.6)+3*math.sin(x*.2));p.extend(k+r for k in v)
   if c==4:p.append(255)
 return png(cast(p,c,variant),c,w,w),png(p,c,w,w)
SRC1,REF1=fixture(0,3);SRC2,REF2=fixture(1,4)
FILES={"fotografia.png":SRC1,"detal.png":SRC2,"czyste.png":REF1}
def cmd(file,box="x 8 y 8 szerokość 40 wysokość 40"):
 return "Popraw balans bieli w zdjęciu "+file+" według neutralnego obszaru "+box
CASES=[("photo",cmd("fotografia.png"),"fotografia.png",True),("detail",cmd("detal.png"),"detal.png",True),("ambiguous",cmd("fotografia.png","x 40 y 40 szerokość 80 wysokość 80"),"fotografia.png",False),("clean",cmd("czyste.png"),"czyste.png",False),("missing","Popraw balans bieli w zdjęciu fotografia.png","fotografia.png",False)]
def verify(raw,name):
 src,ref=(SRC1,REF1) if name=="photo" else (SRC2,REF2)
 w,h,c,p,_,counts=decode(raw);assert (w,h,c)==(128,128,3 if name=="photo" else 4) and counts==(0,0,w*h)
 a=decode(src)[3];b=decode(ref)[3]
 def mse(x):return sum((x[i+k]-b[i+k])**2 for i in range(0,len(x),c) for k in range(3))/(w*h*3)
 before,after=mse(a),mse(p);assert after<before*.05,(before,after)
 if c==4:assert p[3::4]==b[3::4]
 return {"mse_before":before,"mse_after":after}
