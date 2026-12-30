"""Audit encoded RGB normal vector lengths; no rendering, color conversion, or modification."""
import re
from png_alpha056 import decode
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:wektory|długości|dlugosci)\s+(?:mapy\s+normalnej|normalnych)\s+RGB\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.png)[?!]?',text.strip())
 return m[1] if m else None
def report(raw):
 w,h,ch,pix,_,_=decode(raw)
 if ch not in (3,4):raise ValueError('RGB')
 total=unit=short=long=zero=zneg=transparent=partial=0
 for i in range(0,len(pix),ch):
  if ch==4 and pix[i+3]==0:transparent+=1;continue
  if ch==4 and pix[i+3]!=255:partial+=1
  total+=1;x,y,z=(2*p-255 for p in pix[i:i+3]);ss=x*x+y*y+z*z
  if 100*ss<81*65025:short+=1
  elif 100*ss>121*65025:long+=1
  else:unit+=1
  if 25*ss<65025:zero+=1
  if z<0:zneg+=1
 return f'Normalna RGB {w} × {h}: sprawdzone piksele {total}; długość 0,9–1,1: {unit}, za krótkie {short}, za długie {long}; bliskie zeru (<0,2): {zero}, ujemne Z: {zneg}. Pominięte całkowicie przezroczyste {transparent}, częściowo przezroczyste wliczone {partial}.\nSurowe próbki RGB jako XYZ (2·kanał/255−1). To kontrola danych, nie ocena oświetlenia ani zgodności konwencji +Y/−Y. Nie sprawdzam kodowania dwukanałowego, skompresowanego ani przestrzeni koloru. Bez zmian.'
def run(w,path):
 p=safe_path(w.root,path,{'.png'})
 with p.open('rb') as f:return report(f.read(8*1024*1024+1))
