"""Non-destructive extraction of exact channel sample values to grayscale PNG."""
import re,struct,zlib,os
from png_alpha056 import decode
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r'(?iu)(?:wyodrębnij|wyodrebnij|wydziel)\s+(?:kanał|kanal)\s+([RGBA])\s+z\s+([A-Za-z0-9_./-]{1,160}\.png)\s+(?:jako|do)\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.png)[?!]?',text.strip())
 return (m[1].upper(),m[2],m[3]) if m else None
def convert(raw,channel):
 w,h,ch,pix,_,_=decode(raw)
 if channel not in 'RGBA' or len(channel)!=1 or ch not in (2,3,4) or channel=='A' and ch not in (2,4) or channel!='A' and ch not in (3,4):raise ValueError('channel')
 idx=ch-1 if channel=='A' else 'RGB'.index(channel)
 samples=pix[idx::ch]
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 scan=b''.join(b'\0'+samples[y*w:(y+1)*w] for y in range(h))
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,0,0,0,0))+chunk(b'IDAT',zlib.compress(scan,6))+chunk(b'IEND',b'')
 a,b,c,check,_,_=decode(out)
 if (a,b,c)!=(w,h,1) or check!=samples:raise ValueError('verify')
 return out,w,h
def run(w,req):
 channel,src,dst=req
 source=safe_path(w.root,src,{'.png'});dest=safe_path(w.root,dst,{'.png'},must_exist=False)
 for i,p in enumerate(dest.parent.iterdir()):
  if i>=2000:raise ValueError('too many files')
  if p.name.casefold()==dest.name.casefold():raise FileExistsError('copy exists')
 with source.open('rb') as f:raw=f.read(8*1024*1024+1)
 out,width,height=convert(raw,channel)
 with dest.open('xb') as f:f.write(out);f.flush();os.fsync(f.fileno())
 if dest.read_bytes()!=out:raise OSError('verification')
 return f'Zapisano osobny PNG {dst}: kanał {channel}, {width} × {height}, skala szarości 8-bit. Dokładne wartości próbek, bez konwersji barw ani metadanych koloru. Oryginał bez zmian.'
