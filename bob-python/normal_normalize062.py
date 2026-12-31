"""Normalize RGB tangent-vector length without inventing unknown directions."""
import math,re,struct,zlib
from png_alpha056 import decode
from program_adapters import safe_path
BAD="Nie przygotowałem kopii mapy normalnej. Wymagany RGB/RGBA PNG 8-bit, bez przeplotu, maks. 1 MP."
def request(t):
 m=re.fullmatch(r"(?iu)(?:znormalizuj|popraw\s+długość|popraw\s+dlugosc)\s+wektor(?:y|ów|ow)\s+mapy\s+normalnej\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.png)[?!]?",t.strip())
 return m[1] if m else None
def convert(raw):
 w,h,c,p,_,_=decode(raw)
 if c not in (3,4):raise ValueError(BAD)
 pixel=bytearray(p);changed=zero=hidden=0
 for i in range(0,len(p),c):
  if c==4 and p[i+3]==0:hidden+=1;continue
  vec=[2*p[i+k]-255 for k in range(3)];ss=sum(v*v for v in vec)
  if ss*25<65025:zero+=1;continue
  scale=math.sqrt(ss)
  vals=[max(0,min(255,math.floor((v/scale+1)*127.5+.5))) for v in vec]
  if vals!=list(p[i:i+3]):changed+=1
  pixel[i:i+3]=bytes(vals)
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 scan=b''.join(b'\0'+pixel[y*w*c:(y+1)*w*c] for y in range(h))
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2 if c==3 else 6,0,0,0))+chunk(b'IDAT',zlib.compress(scan,6))+chunk(b'IEND',b'')
 a,b,ch,result,_,_=decode(out)
 if (a,b,ch)!=(w,h,c) or result!=pixel:raise ValueError(BAD)
 return out,w,h,changed,zero,hidden
def run(w,path):
 p=safe_path(w.root,path,{'.png'})
 with p.open('rb') as f:return convert(f.read(8*1024*1024+1))
def answer(w,h,changed,zero,hidden):
 return f"Przygotowałem znormalizowaną kopię normalnej {w} × {h}. Zmienione wektory: {changed}; bliskie zeru pozostawione: {zero}; przezroczyste pominięte: {hidden}. Zachowałem kierunki z dokładnością kwantyzacji RGB8 i alfa. Wektorów bliskich zeru nie da się wiarygodnie odtworzyć; nie zmieniam konwencji Y ani ujemnego Z. Metadane pominięte, oryginał bez zmian. Zapisz kopię poniżej."
