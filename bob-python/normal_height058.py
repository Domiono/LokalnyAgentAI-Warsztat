"""Convert explicit 8-bit height data to tangent OpenGL +Y normals."""
import re,math,struct,zlib,os
from png_alpha056 import decode
from program_adapters import safe_path
CAP=8*1024*1024
P=r'([A-Za-z0-9_./-]{1,160}\.png)';DEST=r'([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.png)'
def request(text):
 m=re.fullmatch(r'(?iu)(?:zrób|zrob|utwórz|utworz)\s+map(?:ę|e)\s+normaln(?:ą|a)\s+z\s+mapy\s+wysoko(?:ś|s)ci\s+'+P+r'\s+jako\s+'+DEST+r'\s+(?:siła|sila)\s+([1-8])(?:\s+(bezszwowa))?[?!]?',text.strip())
 return (m[1],m[2],int(m[3]),bool(m[4])) if m else None
def convert(raw,strength,tile):
 w,h,ch,pix,_,_=decode(raw)
 if w<2 or h<2 or type(strength) is not int or not 1<=strength<=8:raise ValueError('size or strength')
 heights=bytearray(w*h)
 for i in range(w*h):
  j=i*ch;v=pix[j]
  if ch>=3 and (pix[j+1]!=v or pix[j+2]!=v) or ch in (2,4) and pix[j+ch-1]!=255:raise ValueError('height grayscale opaque')
  heights[i]=v
 if tile and (w<3 or h<3 or any(heights[y*w]!=heights[y*w+w-1] for y in range(h)) or heights[:w]!=heights[-w:]):raise ValueError('input edges')
 def sample(x,y):
  if tile:x%=w-1;y%=h-1
  else:x=min(w-1,max(0,x));y=min(h-1,max(0,y))
  return heights[y*w+x]/255
 normal=bytearray(w*h*3)
 for y in range(h):
  for x in range(w):
   dx=(sample(x+1,y)-sample(x-1,y))*strength;dy=(sample(x,y+1)-sample(x,y-1))*strength;mag=math.sqrt(1+dx*dx+dy*dy);j=(y*w+x)*3
   normal[j:j+3]=bytes(int(v*255+.5) for v in (.5-.5*dx/mag,.5+.5*dy/mag,.5+.5/mag))
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 scan=b''.join(b'\0'+normal[y*w*3:(y+1)*w*3] for y in range(h));out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(scan))+chunk(b'IEND',b'')
 a,b,c,p,_,_=decode(out)
 if (a,b,c)!=(w,h,3) or p!=normal:raise ValueError('verify')
 return out,w,h
def report(req,w,h):return f'Zapisano osobną mapę normalną PNG {req[1]}: {w} × {h}, OpenGL +Y, siła {req[2]}. '+('Okresowe sąsiedztwo z potwierdzonymi równymi krawędziami wejścia. ' if req[3] else 'Krawędzie liczone przez ograniczenie do obrazu. ')+'Z wyraźnie wskazanej mapy wysokości jako danych liniowych, bez zgadywania koloru ani skalowania; oryginał bez zmian.'
def run(ws,req):
 src=safe_path(ws.root,req[0],{'.png'});dest=safe_path(ws.root,req[1],{'.png'},must_exist=False)
 for i,p in enumerate(dest.parent.iterdir()):
  if i>=2000:raise ValueError('file cap')
  if p.name.casefold()==dest.name.casefold():raise FileExistsError('copy exists')
 with src.open('rb') as f:raw=f.read(CAP+1)
 out,w,h=convert(raw,req[2],req[3])
 with dest.open('xb') as f:f.write(out);f.flush();os.fsync(f.fileno())
 if dest.read_bytes()!=out:raise OSError('verification')
 return report(req,w,h)
