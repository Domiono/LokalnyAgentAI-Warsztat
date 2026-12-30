"""Conservative local GDScript signal declaration and emission audit."""
import re
from program_adapters import safe_path
NAME=r"[A-Za-z_][A-Za-z0-9_]*"
DECL=re.compile(r"^signal\s+("+NAME+r")(?:\([^()]*\))?\s*(?:#.*)?$")
EMIT=re.compile(r'^\s*emit_signal\(\s*&?"('+NAME+r')"\s*(?:,\s*[^()#]+)?\)\s*(?:#.*)?$')
DIRECT=re.compile(r"^\s*("+NAME+r")\.emit\([^()#]*\)\s*(?:#.*)?$")
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|zweryfikuj)\s+(?:sygnały|sygnaly)\s+(?:w\s+)?(?:skryptu\s+|skrypcie\s+)?([A-Za-z0-9_./-]{1,160}\.gd)[?!]?',text.strip())
 return m[1] if m else None
def report(text):
 lines=text.splitlines()
 if len(lines)>5000 or '"""' in text or "'''" in text or any(re.match(r"^\s*class\s+",l) for l in lines):raise ValueError("unsupported")
 declared={m[1] for l in lines if (m:=DECL.fullmatch(l))}
 present=unknown=0;rows=[]
 for i,l in enumerate(lines,1):
  m=EMIT.fullmatch(l) or DIRECT.fullmatch(l)
  if not m:continue
  name=m[1]
  if name in declared:present+=1
  else:
   unknown+=1
   if len(rows)<10:rows.append(f"• wiersz {i}: {name}")
 out=f"Sygnały: lokalne deklaracje {len(declared)}, emisje z lokalną deklaracją {present}, emisje bez lokalnej deklaracji {unknown}."
 if rows:out+="\n"+"\n".join(rows)
 return out+"\nTylko proste deklaracje i literalne wywołania emit_signal / nazwa.emit. Brak lokalnej deklaracji nie oznacza błędu: sygnał może być odziedziczony lub należeć do obiektu. Nie wykonuję skryptu ani nie zmieniam pliku."
def run(w,path):
 p=safe_path(w.root,path,{'.gd'})
 with p.open('rb') as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError('limit')
 return report(raw.decode('utf-8-sig'))
