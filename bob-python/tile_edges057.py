"""Exact opposite-edge sample differences, not a seamlessness certification."""
import re
from png_alpha056 import decode
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|porównaj|porownaj)\s+(?:łączenie|laczenie|krawędzie|krawedzie)\s+tekstury\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.png)[?!]?',text.strip())
 return m[1] if m else None
def report(raw):
 w,h,ch,pix,_,_=decode(raw)
 if w<2 or h<2:raise ValueError('dimensions')
 def stats(pairs):
  count=total=peak=0
  for a,b in pairs:
   ds=[abs(pix[a*ch+i]-pix[b*ch+i]) for i in range(ch)]
   count+=bool(max(ds));total+=sum(ds);peak=max(peak,max(ds))
  return count,total,peak
 lr,s,m=stats((y*w,y*w+w-1) for y in range(h))
 tb,t,n=stats((x,(h-1)*w+x) for x in range(w))
 return f'PNG {w} × {h}, kanały {ch}. Lewa–prawa: różne pary {lr}/{h}, średnia różnica {s/(h*ch):.2f}, maks. {m}. Góra–dół: różne pary {tb}/{w}, średnia różnica {t/(w*ch):.2f}, maks. {n}.\nPorównuję surowe próbki kanałów 0–255 (w tym alfa, jeśli istnieje). To wskazówka dotycząca szwu, nie potwierdzenie bezszwowości ani ocena wyglądu w grze. Oryginał bez zmian.'
def run(w,path):
 p=safe_path(w.root,path,{'.png'})
 with p.open('rb') as f:return report(f.read(8*1024*1024+1))
