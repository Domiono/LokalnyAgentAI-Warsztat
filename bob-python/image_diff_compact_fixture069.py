"""Synthetic opaque 1MP inputs, known per-pixel red difference mask."""
from material_jobs import png_bytes
import random
def files():
 r=random.Random(69);w=h=1024
 a=r.randbytes(w*h*3)
 b=bytearray(a);mask=bytearray(len(a))
 # Same-sized unrelated opaque RGB images with heterogeneous channel changes.
 for i in range(0,len(a),3):
  if i%15==0:b[i]=(a[i]+19)%256;b[i+1]=(a[i+1]+123)%256
  elif i%9==0:b[i+2]=255-a[i+2]
  mask[i]=max(abs(a[i+j]-b[i+j]) for j in range(3))
 # Negative cases are valid PNGs too, except corrupt CRC; must hold.
 other=png_bytes(32,16,bytes([0,0,0])*512,3)
 oversized=png_bytes(1024,1025,bytes([1,2,3])*(1024*1025),3)
 import struct,zlib
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 alpha=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1024,1024,8,6,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+bytes([0,0,0,127])*1024)*1024))+chunk(b'IEND',b'')
 bpng=png_bytes(w,h,b,3)
 return {'a.png':png_bytes(w,h,a,3),'b.png':bpng,'other.png':other,'oversized.png':oversized,'alpha.png':alpha,'broken.png':bpng[:-1]+bytes([bpng[-1]^1])},bytes(mask)
if __name__=='__main__':
 import sys
 from pathlib import Path
 p=Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=True)
 fs,mask=files()
 for n,b in fs.items():(p/n).write_bytes(b)
 (p/'mask.rgb').write_bytes(mask)
