"""Exact same-size opaque PNG pixel comparison and separate red difference mask."""
import re
from image_palette055 import decode_opaque
from material_jobs import png_bytes
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)porównaj\s+obrazy\s+([A-Za-z0-9_./-]{1,160}\.png)\s+(?:i|oraz)\s+([A-Za-z0-9_./-]{1,160}\.png)[?!]?|porownaj\s+obrazy\s+([A-Za-z0-9_./-]{1,160}\.png)\s+(?:i|oraz)\s+([A-Za-z0-9_./-]{1,160}\.png)[?!]?",text.strip())
 return tuple(v for v in m.groups() if v is not None) if m else None
def compare(raw1,raw2):
 def size_limit(w,h):
  if w*h>1024*1024:raise ValueError("Limit 1 megapiksela.")
 w,h,a=decode_opaque(raw1,before_pixels=size_limit)
 def same_size(w2,h2):
  if (w,h)!=(w2,h2):raise ValueError("Różne wymiary.")
 w2,h2,b=decode_opaque(raw2,before_pixels=same_size)
 # Keep result small enough to display and save; comparisons still exact.
 mask=bytearray(len(a));changed=total=peak=0;n=w*h
 for i in range(0,len(a),3):
  d0=abs(a[i]-b[i]);d1=abs(a[i+1]-b[i+1]);d2=abs(a[i+2]-b[i+2]);d=max(d0,d1,d2)
  mask[i]=d;changed+=int(d>0);total+=d0+d1+d2;peak=max(peak,d)
 del a,b # Exact inputs are no longer needed while independently verifying the encoded mask.
 data=png_bytes(w,h,mask,3);cw,ch,pixels=decode_opaque(data)
 if (cw,ch)!=(w,h) or pixels!=mask:raise ValueError("Niepotwierdzona mapa.")
 tenths=(changed*1000+n//2)//n;hundredths=(total*100+(n*3)//2)//(n*3)
 answer=f"Porównanie PNG {w} × {h}: zmienione piksele {changed}/{n} ({tenths//10},{tenths%10}%). Średnia różnica kanału RGB: {hundredths//100},{hundredths%100:02d}/255; maksimum: {peak}/255."
 return data,answer+"\nMapa różnic: czarny oznacza identyczny piksel, czerwony — wielkość największej różnicy kanału RGB. To porównanie pikseli, nie ocena jakości obrazu. Oryginały bez zmian."
def run(w,p,q):
 paths=[safe_path(w.root,x,{".png"}) for x in (p,q)]
 if paths[0]==paths[1]:raise ValueError("Podaj dwa różne pliki.")
 raw=[]
 for path in paths:
  with path.open("rb") as f:raw.append(f.read(8*1024*1024+1))
 return compare(*raw)
