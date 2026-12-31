"""Visualize real imported PBR maps under two lights, using the existing CPU renderer."""
import re,base64,struct,zlib
from png_alpha056 import decode
from program_adapters import safe_path
from scene_summary053 import printable
from pbr_project_audit062 import NAMES
from pbr_sphere059 import render
from board_png056 import board
BAD="Nie przygotowałem podglądu PBR. Wymagam czterech nieprzezroczystych PNG 8-bit w jednym folderze, o tych samych kwadratowych wymiarach 2–1024: basecolor i normal RGB/RGBA, roughness i height w szarościach. Normalna OpenGL +Y musi mieć dodatni Z i poprawną długość."
def request(t):
 m=re.fullmatch(r"(?iu)(?:pokaż|pokaz|zwizualizuj)\s+materiał\s+PBR\s+z\s+folderu\s+([A-Za-z0-9_./-]{1,125})\s+na\s+kuli(?:\s+(metal|dielektryk))?[?!]?",t.strip())
 if not m:m=re.fullmatch(r"(?iu)(?:pokaż|pokaz|zwizualizuj)\s+material\s+PBR\s+z\s+folderu\s+([A-Za-z0-9_./-]{1,125})\s+na\s+kuli(?:\s+(metal|dielektryk))?[?!]?",t.strip())
 return (m[1],(m[2] or "").lower()=="metal") if m and printable("res://"+m[1]) else None
def scan(raw,wanted,n=None):
 w,h,c,p,_,alpha=decode(raw)
 if w!=h or not 2<=w<=1024 or (n is not None and w!=n) or c not in ((3,4) if wanted>1 else (1,)) or alpha[0]+alpha[1]:raise ValueError(BAD)
 if c==4:p=bytes(p[i] for i in range(len(p)) if i%4!=3)
 stride=w*wanted
 return w,b"".join(b"\0"+p[y*stride:(y+1)*stride] for y in range(h)),p
def run(work,folder,metal):
 maps=[];n=None
 for i,name in enumerate(NAMES):
  p=safe_path(work.root,folder+"/"+name+".png",{".png"})
  with p.open("rb") as f:raw=f.read(8*1024*1024+1)
  n,b,pixels=scan(raw,3 if i<2 else 1,n)
  if i==1:
   for j in range(0,len(pixels),3):
    x,y,z=(2*pixels[j+k]-255 for k in range(3));sq=x*x+y*y+z*z
    if z<=0 or sq*25<16*65025 or sq*25>36*65025:raise ValueError(BAD)
  maps.append(b)
 return board(render(n,metal,maps,"lewej"),render(n,metal,maps,"prawej"))[0],n
def answer(n,metal):
 return f"Podgląd rzeczywistych czterech map PBR {n} × {n} z folderu: światło z lewej na lewej kuli, z prawej na prawej. Tryb {'metal' if metal else 'dielektryk (niemetal)'}, założenie OpenGL +Y, basecolor sRGB, mapy danych liniowe. Uproszczone oświetlenie CPU, nie render silnika ani fotorealistyczna generacja. Oryginały bez zmian."
def handle(chat,cmd):
 try:
  png,n=run(chat.s.w,*cmd)
  return chat.result(answer(n,cmd[1]),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode())
 except (OSError,ValueError,TypeError,KeyError,IndexError,struct.error,zlib.error):return chat.result(BAD)
