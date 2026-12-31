"""Estimate dominant colors in a bounded opaque local PNG, without inference."""
import re,struct
from collections import defaultdict
from material_photo import decode_png_bytes
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)(?:pokaż|pokaz|podaj|sprawdź|sprawdz)\s+(?:dominujące|dominujace)\s+kolory\s+(?:obrazu|tekstury|png)\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.png)[?!]?",text.strip())
 return m.group(1) if m else None
def decode_opaque(raw,*,before_pixels=None):
 if not 33<=len(raw)<=8*1024*1024:raise ValueError("PNG za duży.")
 pos=8;ended=False
 while pos+12<=len(raw):
  n=struct.unpack_from(">I",raw,pos)[0];kind=raw[pos+4:pos+8];end=pos+12+n
  if end>len(raw):raise ValueError("Niepoprawny PNG.")
  if kind==b"tRNS":raise ValueError("Przezroczystość.")
  pos=end
  if kind==b"IEND":ended=n==0;break
 if not ended or pos!=len(raw):raise ValueError("Niepełny PNG.")
 w,h,rgb,_=decode_png_bytes(raw,before_pixels=before_pixels)
 return w,h,rgb

def palette(raw):
 w,h,rgb=decode_opaque(raw);nx=min(w,64);ny=min(h,64);bins=defaultdict(lambda:[0,0,0,0])
 for j in range(ny):
  y=(2*j+1)*h//(2*ny)
  for i in range(nx):
   x=(2*i+1)*w//(2*nx);idx=(y*w+x)*3;r,g,b=rgb[idx:idx+3];v=bins[(r>>4,g>>4,b>>4)]
   v[0]+=1;v[1]+=r;v[2]+=g;v[3]+=b
 total=nx*ny;lines=[f"Dominujące kolory PNG ({w} × {h}, próbki {total}):"]
 for _,(n,r,g,b) in sorted(bins.items(),key=lambda x:(-x[1][0],x[0]))[:5]:
  color="#%02X%02X%02X"%tuple((v+n//2)//n for v in (r,g,b));tenths=(n*1000+total//2)//total
  lines.append(f"• {color} — {tenths//10},{tenths%10}% próbek")
 return "\n".join(lines)+"\nTo przybliżona paleta próbkowanych kolorów z grupowaniem po 16 odcieni na kanał, nie pełna analiza obrazu. Plik bez zmian."
def run(w,path):
 p=safe_path(w.root,path,{".png"})
 with p.open("rb") as f:raw=f.read(8*1024*1024+1)
 return palette(raw)
