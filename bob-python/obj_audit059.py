"""Small, bounded Wavefront OBJ declaration/index audit, no import or rendering."""
import re,math
from program_adapters import safe_path
CAP=2_000_000;MAX_LINES=50000;MAX_REFS=200000
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:model|siatkę|siatke)\s+OBJ\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.obj)[?!]?',text.strip())
 return m[1] if m else None
NUMBER=re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")
INDEX=re.compile(r"-?[0-9]{1,9}(?:/(?:-?[0-9]{1,9})?(?:/-?[0-9]{1,9})?)?")
def report(text):
 if len(text)>CAP:raise ValueError('limit')
 lines=text.lstrip('\ufeff').splitlines()
 if len(lines)>MAX_LINES:raise ValueError('limit')
 counts=[0,0,0];faces=[];bad_values=other=refs=0
 for line,raw in enumerate(lines,1):
  s=raw.split('#',1)[0].strip()
  if not s:continue
  if s.endswith('\\') or len(s)>16000:raise ValueError('continuation or line')
  p=s.split();kind=p[0];args=p[1:]
  if kind in ('v','vt','vn'):
   k=('v','vt','vn').index(kind);valid=(len(args) in ((3,4),(1,2,3),(3,))[k])
   try:valid=valid and all(NUMBER.fullmatch(x) and math.isfinite(float(x)) for x in args)
   except (ValueError,OverflowError):valid=False
   counts[k]+=1
   if not valid:bad_values+=1
  elif kind=='f':
   refs+=len(args)
   if refs>MAX_REFS:raise ValueError('limit')
   if len(args)<3 or len(args)>512:faces.append((line,0,None));continue
   # Relative indices use counts at this declaration. Positive indices
   # may point forward; only the maximum for each index kind is needed.
   face=[0,0,0]
   for token in args:
    if not INDEX.fullmatch(token) or token.endswith('/'):
     face=None;break
    vals=token.split('/')
    for j,x in enumerate(vals):
     if x:
      v=int(x)
      if v==0 or (v<0 and -v>counts[j]):face=None;break
      if v>face[j]:face[j]=v
    if face is None:break
   faces.append((line,len(args),face))
  elif kind in ('l','p','curv','curv2','surf'):other+=1
 if not counts[0] and not faces:raise ValueError('not OBJ geometry')
 good=bad=tri=0;bad_lines=[]
 for line,n,face in faces:
  if face is None or any(v>counts[j] for j,v in enumerate(face)):
   bad+=1
   if len(bad_lines)<10:bad_lines.append(str(line))
  else:good+=1;tri+=n-2
 return f'OBJ: deklaracje v {counts[0]}, vt {counts[1]}, vn {counts[2]}; ściany z poprawnym zakresem indeksów {good}, błędne {bad}; nieprawidłowe deklaracje liczbowe {bad_values}. Szacunek trójkątów ścian poprawnych zakresowo (n−2): {tri}. Pominięte deklaracje linii/punktów/krzywych {other}.'+('\nBłędne ściany w wierszach: '+', '.join(bad_lines)+'.' if bad_lines else '')+'\nTylko jawne deklaracje i zakresy indeksów, bez MTL, triangulacji, oceny kształtu lub renderowania. Nie pobierałem zasobów ani nie zmieniłem pliku.'
def run(w,path):
 p=safe_path(w.root,path,{'.obj'})
 with p.open('rb') as f:raw=f.read(CAP+1)
 if len(raw)>CAP:raise ValueError('limit')
 return report(raw.decode('utf-8-sig'))
