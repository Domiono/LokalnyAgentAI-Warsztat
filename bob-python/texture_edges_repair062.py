"""Blend opposite edge strips of a bounded opaque PNG; preserve the interior."""
import re,struct,zlib
from png_alpha056 import decode
from program_adapters import safe_path
BAD="Nie przygotowałem kopii. Wymagam nieprzezroczystego PNG RGB lub szarości 8-bit, bez przeplotu, do 1 MP; pas 1–64 px i najwyżej połowa wymiaru."
def request(t):
 m=re.fullmatch(r"(?iu)(?:wyrównaj|wyrownaj|wygładź|wygladz)\s+(?:krawędzie|krawedzie)\s+tekstury\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.png)\s+pas\s+([0-9]{1,2})\s*px[?!]?",t.strip())
 return (m[1],int(m[2])) if m else None
def convert(raw,n):
 w,h,c,p,_,alpha=decode(raw)
 if c not in (1,3,4) or alpha[0] or alpha[1] or not 1<=n<=64 or 2*n>min(w,h):raise ValueError(BAD)
 q=bytearray(p)
 # Use exact integer symmetric weighting, monotonically reduced to strip interior.
 def pair(a,b,k):
  for j in range(c):
   x,y=q[a+j],q[b+j];weight=n-k;den=2*n
   q[a+j]=(x*(den-weight)+y*weight+den//2)//den
   q[b+j]=(y*(den-weight)+x*weight+den//2)//den
 for y in range(h):
  for k in range(n):pair((y*w+k)*c,(y*w+w-1-k)*c,k)
 for x in range(w):
  for k in range(n):pair((k*w+x)*c,((h-1-k)*w+x)*c,k)
 if not all(q[(y*w)*c:(y*w+1)*c]==q[(y*w+w-1)*c:(y*w+w)*c] for y in range(h)) or q[:w*c]!=q[-w*c:]:raise ValueError(BAD)
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 scan=b''.join(b'\0'+q[y*w*c:(y+1)*w*c] for y in range(h))
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,{1:0,3:2,4:6}[c],0,0,0))+chunk(b'IDAT',zlib.compress(scan,6))+chunk(b'IEND',b'')
 a,b,ch,result,_,_=decode(out)
 if (a,b,ch)!=(w,h,c) or result!=q:raise ValueError(BAD)
 return out,w,h
def run(work,path,n):
 p=safe_path(work.root,path,{'.png'})
 with p.open('rb') as f:return convert(f.read(8*1024*1024+1),n)
def answer(w,h,n):
 return f"Przygotowałem kopię tekstury {w} × {h}, pas {n} px. Przeciwległe krawędzie mają identyczne próbki; środek poza pasami bez zmian. To wyrównanie krawędzi, nie gwarancja niewidocznego wzoru. Stosuj do koloru lub map w szarościach, nie do map normalnych RGB. Metadane pominięte; oryginał bez zmian. Zapisz kopię poniżej."
