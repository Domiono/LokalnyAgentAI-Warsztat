"""Known synthetic homogeneous texture with deliberately multiplied smooth lighting."""
import math,struct,zlib
from png_alpha056 import decode
Q="Wyrównaj nierówne oświetlenie na zdjęciu tekstury cegla.png"
Q2="Usuń cienie z tekstury kamien.png"
BAD="Usuń cienie z tekstury kontrast.png"
ALPHA="Wyrównaj oświetlenie na teksturze alpha.png" # unsupported grammar? use alternate
ALPHA="Wyrównaj oświetlenie na pliku alpha.png"
W,H=128,128
def s(v):return round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055))
def lin(n):
 v=n/255
 return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def png(data,c):
 def chunk(t,x):return struct.pack(">I",len(x))+t+x+struct.pack(">I",zlib.crc32(t+x)&0xffffffff)
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2 if c==3 else 6,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(b"\0"+data[y*W*c:(y+1)*W*c] for y in range(H)),6))+chunk(b"IEND",b"")
def fixture(variant,c):
 target=bytearray();lit=bytearray()
 for y in range(H):
  for x in range(W):
   # Fine-scale real albedo variation (4px repeated checker and finer flecks)
   detail=.82+.18*((x//2+y//2)%2)+.01*((x+y)%3)
   base=(.29,.17,.10) if variant==0 else (.22,.25,.27)
   gain=math.exp((x-(W-1)/2)/W*.88+(y-(H-1)/2)/H*.29) if variant==0 else math.exp((y-(H-1)/2)/H*-.94+(x-(W-1)/2)/W*.13)
   target.extend(s(b*detail) for b in base);lit.extend(s(b*detail*gain) for b in base)
   if c==4:target.append(255);lit.append(255)
 return png(lit,c),png(target,c)
SRC1,REF1=fixture(0,3);SRC2,REF2=fixture(1,4)
FILES={"cegla.png":SRC1,"kamien.png":SRC2,"kontrast.png":png(bytes(v for y in range(H) for x in range(W) for v in ([50,50,50] if x<W//2 else [220,220,220])),3),"alpha.png":png(bytes([150,120,90,128]*(W*H)),4)}
CASES=[("cegla",Q,"cegla.png",True),("kamien",Q2,"kamien.png",True),("kontrast",BAD,"kontrast.png",False),("alpha",ALPHA,"alpha.png",False)]
def verify(raw,name):
 src,ref=(SRC1,REF1) if name=="cegla" else (SRC2,REF2)
 w,h,c,p,_,_=decode(raw);assert (w,h,c)==(W,H,3 if name=="cegla" else 4)
 _,_,_,a,_,_=decode(src);_,_,_,b,_,_=decode(ref)
 def mae(x,y):return sum(abs(lin(x[i+k])-lin(y[i+k])) for i in range(0,len(x),c) for k in range(3))/(W*H*3)
 before,after=mae(a,b),mae(p,b)
 assert after<.24*before,(before,after)
 if c==4:assert p[3::4]==b[3::4]
 # Adjacent fine pattern contrast is preserved (linear RGB).
 def local(x):return sum(abs(lin(x[((y*W+z)*c)])-lin(x[((y*W+z+1)*c)])) for y in range(H) for z in range(W-1))/(H*(W-1))
 assert abs(local(p)-local(b))<.12*local(b)
 # On nonzero RGB samples, channel hue ratio remains within quantization error.
 ratio=sum(abs(lin(p[i+1])/lin(p[i])-lin(a[i+1])/lin(a[i])) for i in range(0,len(p),c))/(W*H)
 assert ratio<.025
 return {"mae_before":before,"mae_after":after,"improvement_pct":100*(1-after/before),"fine_contrast_ratio":local(p)/local(b),"color_ratio_error":ratio}
