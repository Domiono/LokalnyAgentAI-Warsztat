"""Lossless crop of fully transparent outer margins; separate RGBA PNG."""
import re,zlib,struct
from png_alpha056 import decode
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)(?:przytnij|usuń|usun)\s+(?:przezroczyste\s+marginesy|przezroczyste\s+obramowanie)\s+(?:w\s+)?pliku\s+([A-Za-z0-9_./-]{1,160}\.png)[?!]?",text.strip())
 return m[1] if m else None
def crop(raw):
 w,h,ch,pixels,(x0,y0,x1,y1),_=decode(raw)
 if ch!=4 or x1<0:raise ValueError("RGBA/visible")
 tw=x1-x0+1;th=y1-y0+1
 if tw==w and th==h:raise ValueError("no margins")
 expected=b"".join(pixels[(y*w+x0)*4:(y*w+x1+1)*4] for y in range(y0,y1+1))
 def chunk(kind,data):return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
 scan=b"".join(b"\0"+expected[y*tw*4:(y+1)*tw*4] for y in range(th))
 out=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",tw,th,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(scan,6))+chunk(b"IEND",b"")
 a,b,c,check,_,_=decode(out)
 if (a,b,c)!=(tw,th,4) or check!=expected:raise ValueError("verification")
 return out,w,h,tw,th,x0,y0
def run(w,path):
 p=safe_path(w.root,path,{".png"})
 with p.open("rb") as f:return crop(f.read(8*1024*1024+1))
