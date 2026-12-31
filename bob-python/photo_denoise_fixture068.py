"""Known-reference noisy photos; measured PSNR and retained actual strong edges."""
import math,random,struct,zlib
from png_alpha056 import decode
Q="Odszum zdjęcie fotografia.png"
Q2="Usuń szum z tekstury detal.png"
BAD="Odszum zdjęcie alpha.png"
CLEAN="Odszum zdjęcie czyste.png"
W,H=128,128
def png(data,c):
 def chunk(t,x):return struct.pack(">I",len(x))+t+x+struct.pack(">I",zlib.crc32(t+x)&0xffffffff)
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2 if c==3 else 6,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(b"\0"+data[y*W*c:(y+1)*W*c] for y in range(H)),6))+chunk(b"IEND",b"")
def fixture(variant,c):
 rng=random.Random(68071+variant);ref=bytearray();noisy=bytearray()
 for y in range(H):
  for x in range(W):
   # Distinct chromatic boundary plus real small smooth detail and repeating lines.
   v=(80,130,165) if x<64 else (175,100,75)
   for i,base in enumerate(v):
    if variant:base+=10*((x//8+y//8)%2)
    smooth=round(4*math.sin(y*.4)+3*math.sin(x*.17))
    true=base+smooth;ref.append(true);noisy.append(max(0,min(255,round(true+rng.gauss(0,9+variant*3)))))
   if c==4:ref.append(255);noisy.append(255)
 return png(noisy,c),png(ref,c)
SRC1,REF1=fixture(0,3);SRC2,REF2=fixture(1,4)
FILES={"fotografia.png":SRC1,"detal.png":SRC2,"alpha.png":png(bytes([150,120,90,128]*(W*H)),4),"czyste.png":png(bytes([150,120,90]*(W*H)),3)}
CASES=[("photo",Q,"fotografia.png",True),("detail",Q2,"detal.png",True),("alpha",BAD,"alpha.png",False),("clean",CLEAN,"czyste.png",False)]
def verify(raw,name):
 src,ref=(SRC1,REF1) if name=="photo" else (SRC2,REF2)
 w,h,c,p,_,counts=decode(raw);assert (w,h,c)==(W,H,3 if name=="photo" else 4) and counts==(0,0,w*h)
 _,_,_,a,_,_=decode(src);_,_,_,b,_,_=decode(ref)
 def mse(x):return sum((x[i+k]-b[i+k])**2 for i in range(0,len(x),c) for k in range(3))/(W*H*3)
 before,after=mse(a),mse(p);gain=10*math.log10(before/after);assert gain>4.5,(before,after)
 if c==4:assert p[3::4]==b[3::4]
 # Exact known strong chromatic edge, measured average contrast both sides.
 def edge(x):return sum(abs(x[(y*W+63)*c+k]-x[(y*W+64)*c+k]) for y in range(H) for k in range(3))/(H*3)
 ratio=edge(p)/edge(b);assert .92<=ratio<=1.08,ratio
 assert abs(sum(p)-sum(a))/len(p)<1.5
 return {"mse_before":before,"mse_after":after,"psnr_gain_db":gain,"strong_edge_ratio":ratio}
