"""Find textual same-line call candidates in bounded Python and GDScript."""
import re
from project_audit052 import read_bytes,safe_label,LIMIT,MAX_BYTES
def request(text):
 m=re.fullmatch(r"(?iu)(?:gdzie\s+(?:wywołuję|wywoluje|wywoływana\s+jest|wywolywana\s+jest)|(?:znajdź|znajdz|pokaż|pokaz)\s+wywołania|(?:znajdź|znajdz|pokaż|pokaz)\s+wywolania)\s+(?:funkcji|funkcję|funkcje|metody)\s+([A-Za-z_][A-Za-z0-9_]{0,79})(?:\s+w\s+projekcie)?[?!]?",text.strip())
 return m.group(1) if m else None
def calls(source,name):
 p=re.compile(r"(?<!\w)"+re.escape(name)+r"\s*\(")
 state="";hits=[];partial=False
 for n,line in enumerate(source.splitlines(),1):
  if n>5000:partial=True;break
  chars=list(line);i=0
  while i<len(line):
   c=line[i]
   if state:
    step=2 if c=="\\" else len(state) if line.startswith(state,i) else 1
    if c!="\\" and line.startswith(state,i):state=""
    chars[i:min(i+step,len(line))]="~"*min(step,len(line)-i);i+=step;continue
   if c=="#":chars[i:]=" "*(len(line)-i);break
   if c in ("'",'"'):
    state=c*3 if line.startswith(c*3,i) else c
    chars[i:i+len(state)]="~"*len(state);i+=len(state);continue
   i+=1
  if len(state)==1:partial=True
  code="".join(chars)
  for m in p.finditer(code):
   if re.search(r"\b(?:def|func|class)\s+$",code[:m.start()]):continue
   hits.append(n);break
 return hits,partial or bool(state)
def run(w,name):
 inv=w.list_inventory();files=[p for p in inv["files"] if p.lower().endswith((".py",".gd"))]
 scanned=failed=total=matches=0;limited=inv["truncated"] or len(files)>LIMIT;rows=[]
 for path in files[:LIMIT]:
  try:
   raw=read_bytes(w,path)
   if total+len(raw)>MAX_BYTES:limited=True;break
   total+=len(raw);source=raw.decode("utf-8-sig");scanned+=1
   if "-----BEGIN " in source and "PRIVATE KEY-----" in source:limited=True;continue
   lines,partial=calls(source,name);limited|=partial
   for n in lines:
    matches+=1
    if len(rows)<12:rows.append(f"• {safe_label(path)}:{n}")
  except (ValueError,OSError,UnicodeError):failed+=1
 answer=f"Wiersze z kandydatami wywołań {name}: {matches}. Sprawdzono {scanned} plików Python/GDScript; niedostępne: {failed}."
 if rows:answer+="\n"+"\n".join(rows)
 if limited or failed or matches>12:answer+="\nWynik ograniczony; nie wszystkie pliki lub wiersze zostały zweryfikowane."
 return answer+"\nTo dopasowania tekstowe nazwy i nawiasu w tym samym wierszu, nie analiza wykonania ani powiązań funkcji. Pomijam komentarze, literały tekstowe (także interpolacje), deklaracje i wywołania dynamiczne. Bez zmian w projekcie."
