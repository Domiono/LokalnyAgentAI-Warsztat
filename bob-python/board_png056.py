"""Exact sample-value comparison board; no resampling, separate output."""
import re,struct,zlib
from png_alpha056 import decode
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)(?:zestaw|pokaż|pokaz)\s+obrazy\s+([A-Za-z0-9_./-]{1,160}\.png)\s+i\s+([A-Za-z0-9_./-]{1,160}\.png)\s+obok\s+siebie[?!]?",text.strip())
 return m.groups() if m else None
def board(a,b):
 left,right=decode(a),decode(b)
 w=left[0]+8+right[0];h=max(left[1],right[1])
 if w*h>1024*1024:raise ValueError("limit")
 pixels=bytearray(w*h*4)
 for d,offset in ((left,0),(right,left[0]+8)):
  dw,dh,ch,raw,_,_=d
  for y in range(dh):
   for x in range(dw):
    sample=raw[(y*dw+x)*ch:(y*dw+x+1)*ch]
    val=sample if ch==4 else sample+b"\xff" if ch==3 else sample[:1]*3+(sample[1:] if ch==2 else b"\xff")
    j=(y*w+x+offset)*4;pixels[j:j+4]=val
 def chunk(k,d):return struct.pack(">I",len(d))+k+d+struct.pack(">I",zlib.crc32(k+d)&0xffffffff)
 scan=b"".join(b"\0"+pixels[y*w*4:(y+1)*w*4] for y in range(h))
 out=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(scan))+chunk(b"IEND",b"")
 a1,b1,c,p,_,_=decode(out)
 if (a1,b1,c)!=(w,h,4) or p!=pixels:raise ValueError("verify")
 return out,w,h
def run(ws,a,b):
 p,q=(safe_path(ws.root,n,{".png"}) for n in (a,b))
 if p==q:raise ValueError("same source")
 with p.open("rb") as f:raw=f.read(8*1024*1024+1)
 with q.open("rb") as f:other=f.read(8*1024*1024+1)
 return board(raw,other)
