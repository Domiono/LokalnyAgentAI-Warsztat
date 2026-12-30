"""Exact green/Y inversion for explicit normal-map convention conversion, separate PNG copy."""
import re,zlib,struct
from png_alpha056 import decode
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r'(?iu)(?:odwróć|odwroc)\s+(?:kanał|kanal)\s+y\s+mapy\s+normalnej\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.png)[?!]?',text.strip())
 return m[1] if m else None
def convert(raw):
 w,h,ch,pix,_,_=decode(raw)
 if ch not in (3,4):raise ValueError('RGB/RGBA')
 expected=bytearray(pix);expected[1::ch]=bytes(255-g for g in pix[1::ch])
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 scan=b''.join(b'\0'+expected[y*w*ch:(y+1)*w*ch] for y in range(h))
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2 if ch==3 else 6,0,0,0))+chunk(b'IDAT',zlib.compress(scan,6))+chunk(b'IEND',b'')
 a,b,c,check,_,_=decode(out)
 if (a,b,c)!=(w,h,ch) or check!=expected:raise ValueError('verification')
 return out,w,h
def run(w,path):
 p=safe_path(w.root,path,{'.png'})
 with p.open('rb') as f:return convert(f.read(8*1024*1024+1))
