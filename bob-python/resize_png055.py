"""Generate a separate downscaled opaque PNG with bounded box sampling."""
import re
from image_palette055 import decode_opaque
from material_jobs import png_bytes
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)(?:zmniejsz|przeskaluj)\s+(?:obraz|teksturę|teksture|png)\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.png)\s+do\s+([0-9]{1,4})\s*(?:px|pikseli)[?!]?",text.strip())
 return (m[1],int(m[2])) if m else None
def resize(raw,size):
 if not 16<=size<=1024:raise ValueError("Rozmiar 16–1024 px.")
 w,h,rgb=decode_opaque(raw)
 if max(w,h)<=size:raise ValueError("Obraz już ma nie większy wymiar.")
 longest=max(w,h);tw=max(1,(w*size+longest//2)//longest);th=max(1,(h*size+longest//2)//longest)
 if min(tw,th)<16:raise ValueError("Krótszy bok spadłby poniżej 16 px.")
 out=bytearray(tw*th*3)
 for y in range(th):
  y0=y*h//th;y1=(y+1)*h//th
  for x in range(tw):
   x0=x*w//tw;x1=(x+1)*w//tw;r=g=b=0;n=(y1-y0)*(x1-x0)
   for yy in range(y0,y1):
    for xx in range(x0,x1):
     i=(yy*w+xx)*3;r+=rgb[i];g+=rgb[i+1];b+=rgb[i+2]
   j=(y*tw+x)*3;out[j:j+3]=bytes((v+n//2)//n for v in (r,g,b))
 data=png_bytes(tw,th,out,3)
 rw,rh,check=decode_opaque(data)
 if (rw,rh)!=(tw,th) or check!=out:raise ValueError("Niepotwierdzony wynik.")
 return data,w,h,tw,th
def run(w,path,size):
 p=safe_path(w.root,path,{".png"})
 with p.open("rb") as f:raw=f.read(8*1024*1024+1)
 return resize(raw,size)
