"""Audit four conventional material PNGs in a selected project, exact bounded pixels."""
import re
from png_audit_reference069 import decode
from program_adapters import safe_path
from scene_summary053 import printable
NAMES=("basecolor","normal","roughness","height")
BAD="Nie potwierdziłem kompletu map. Wskaż folder z basecolor.png, normal.png, roughness.png i height.png (PNG 8-bit, bez przeplotu, maks. 1 MP każda)."
def request(t):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|przeanalizuj)\s+(?:materiał|material)(?:u)?\s+pbr\s+w\s+folderze\s+([A-Za-z0-9_./-]{1,125})[?!]?",t.strip())
 # Preserve path case.
 if not m:return None
 return m[1] if printable("res://"+m[1]) else ""
def mip(w,h):
 n=0
 while True:
  n+=4*w*h
  if w==h==1:return n
  w=max(1,w//2);h=max(1,h//2)
def measure(raw,name):
 w,h,c,p,_,alpha=decode(raw)
 # exact per-pixel maximum-channel seam differences (one pair per edge pixel)
 x=sum(max(abs(p[(y*w)*c+k]-p[(y*w+w-1)*c+k]) for k in range(c)) for y in range(h))
 y=sum(max(abs(p[i*c+k]-p[((h-1)*w+i)*c+k]) for k in range(c)) for i in range(w))
 lines=[f"{name}: {w} × {h}, kanały {c}; różnica krawędzi X {x}/{h}, Y {y}/{w} (suma/ liczba par)."]
 if alpha[0]+alpha[1]:lines.append(f"  Alfa < 255: {alpha[0]+alpha[1]} pikseli.")
 if name in ("roughness","height"):
  if c==1:
   lo,hi=min(p),max(p);lines.append(f"  Zakres danych: {lo}–{hi} z 255."+(" Jednolita mapa." if lo==hi else ""))
  else:lines.append("  Nie jest jednokanałową mapą danych; sprawdź import i kanał.")
 if name=="normal":
  if c not in (3,4):lines.append("  Nie jest mapą RGB/RGBA; nie oceniam wektorów.")
  else:
   # squared magnitude outside 0.8..1.2 in decoded [-1,1]; approximate quality check.
   bad=negative=0
   for i in range(0,len(p),c):
    v=[2*p[i+k]-255 for k in range(3)];n2=sum(x*x for x in v)
    bad+=int(n2*25<16*65025 or n2*25>36*65025)
    negative+=int(v[2]<0)
   lines.append(f"  Długość wektora poza 0.8–1.2: {bad}/{w*h}; ujemny Z: {negative}/{w*h}.")
 return w,h,mip(w,h),lines
def run(work,folder):
 if not folder:raise ValueError(BAD)
 out=["Kontrola czterech lokalnych map PBR."];dims=[];total=0
 for name in NAMES:
  p=safe_path(work.root,folder+"/"+name+".png",{".png"})
  with p.open("rb") as f:raw=f.read(8*1024*1024+1)
  w,h,n,rows=measure(raw,name);dims.append((w,h));total+=n;out.extend(rows)
 if len(set(dims))!=1:out.append("Mapy mają różne wymiary; sprawdź zamierzony poziom szczegółowości i dopasowanie UV.")
 else:out.append("Wszystkie mapy mają te same wymiary.")
 out.append(f"Łączny szacunek RGBA8 z pełnymi mipmapami: {total} B przed kompresją GPU.")
 out.append("Różnica krawędzi to pomiar, nie automatyczny dowód widocznego szwu. Jednolita mapa może być zamierzona; nie rozpoznaję konwencji Y ani przestrzeni barw. Bez zmian i bez testu GPU.")
 return "\n".join(out)
