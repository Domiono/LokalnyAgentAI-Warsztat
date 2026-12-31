"""Actual side-by-side static GLB geometry at same orthographic scale."""
import re,math,base64,struct,zlib
from natural_chat import fold
from glb_preview060 import N,BG,dot,view_axes,raster
from glb_scene060 import run as scene
from png_alpha056 import decode
from material_jobs import png_bytes
from project_audit052 import safe_label
BAD="Nie przygotowałem porównania wizualnego. Wymagam dwóch różnych statycznych GLB z lokalną geometrią trójkątów, bez skinningu/morphów i kompresji."
def request(t):
 m=re.fullmatch(r"(?iu)(?:porównaj|porownaj|zestaw)\s+wizualnie\s+modele\s+GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+(?:i|oraz|z)\s+([A-Za-z0-9_./-]{1,160}\.glb)(?:\s+(z przodu|z boku|z góry|z gory))?[?!]?",t.strip())
 return (m[1],m[2],{"z przodu":"front","z boku":"side","z gory":"top"}.get(fold(m[3] or ""),"iso")) if m else None
def span(ts,view):
 rx,ry,_=view_axes(view)
 xx=[dot(p,rx) for t in ts for p in t];yy=[dot(p,ry) for t in ts for p in t]
 return max(max(xx)-min(xx),max(yy)-min(yy))
def run(w,a,b,view):
 if a.casefold()==b.casefold():raise ValueError(BAD)
 x=[];y=[];scene(w,a,x);scene(w,b,y)
 if not x or not y:raise ValueError(BAD)
 s=max(span(x,view),span(y,view));images=[decode(raster(t,view,shared_span=s))[3] for t in (x,y)]
 gap=8;width=N*2+gap;rgb=bytearray()
 for row in range(N):
  start=row*N*3;end=start+N*3
  rgb+=images[0][start:end]+bytes((82,88,96))*gap+images[1][start:end]
 return png_bytes(width,N,rgb,3),len(x),len(y)
def handle(chat,cmd):
 a,b,v=cmd
 try:
  png,x,y=run(chat.s.w,*cmd)
  return chat.result(f"Porównanie geometrii GLB w tej samej skali: lewa {safe_label(a)} ({x} trójkątów), prawa {safe_label(b)} ({y} trójkątów). Oba modele centrowane osobno; ten sam widok i przelicznik metrów na piksele. Bez tekstur, animacji i oceny FPS. Oryginały bez zmian.",anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode())
 except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,struct.error,zlib.error):return chat.result(BAD)
