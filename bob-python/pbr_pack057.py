"""Pack exact grayscale PBR samples into RGB (AO, roughness, metallic)."""
import re,struct,zlib
from png_alpha056 import decode
from program_adapters import safe_path
PATH=r'([A-Za-z0-9_./-]{1,160}\.png)'
def request(text):
 m=re.fullmatch(rf'(?iu)(?:spakuj|połącz|polacz)\s+mapy\s+pbr\s+ao\s+{PATH}\s+roughness\s+{PATH}\s+metallic\s+{PATH}[?!]?',text.strip())
 return m.groups() if m else None
def pack(readers):
 dims=None;samples=[]
 for raw in readers:
  w,h,ch,pix,_,_=decode(raw)
  if ch!=1 or (dims is not None and dims!=(w,h)):raise ValueError('grayscale dimensions')
  dims=(w,h);samples.append(pix)
 if len(samples)!=3:raise ValueError('three maps')
 w,h=dims;expected=bytearray(w*h*3)
 for i,data in enumerate(samples):expected[i::3]=data
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 scan=b''.join(b'\0'+expected[y*w*3:(y+1)*w*3] for y in range(h))
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(scan,6))+chunk(b'IEND',b'')
 a,b,c,check,_,_=decode(out)
 if (a,b,c)!=(w,h,3) or check!=expected:raise ValueError('verification')
 return out,w,h
def run(workspace,*paths):
 files=[safe_path(workspace.root,p,{'.png'}) for p in paths]
 if len(set(files))!=3:raise ValueError('distinct maps')
 def read():
  for p in files:
   with p.open('rb') as f:yield f.read(8*1024*1024+1)
 return pack(read())
