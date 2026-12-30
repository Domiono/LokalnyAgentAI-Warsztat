"""Local pre-publication warning for literal credential-like assignments. Never emits values."""
import re
from project_audit052 import read_bytes
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz)\s+(?:dane\s+dostępowe|dane\s+dostepowe)\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.(?:py|gd|js|json|ts))[?!]?",text.strip())
 return m.group(1) if m else None
KEY=r"(?:api[_-]?key|access[_-]?token|auth[_-]?token|client[_-]?secret|password|passwd|private[_-]?key|secret[_-]?key)"
ASSIGN=re.compile(rf"""(?i)^\s*(?:(?:const|let|var)\s+)?(?:["']?){KEY}(?:["']?)\s*[:=]\s*(["'])([^"'\r\n]{{1,}})\1\s*[,;]?\s*(?:(?:#|//).*)?$""")
PEM=re.compile(r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----")
def report(source):
 if len(source)>80000:raise ValueError("limit")
 rows=[];total=0
 for n,line in enumerate(source.splitlines(),1):
  if n>5000:raise ValueError("limit")
  kind=None
  if PEM.search(line):kind="znacznik klucza prywatnego"
  elif ASSIGN.fullmatch(line):kind="literał pod nazwą danych dostępowych"
  if kind:
   total+=1
   if len(rows)<12:rows.append(f"• wiersz {n}: {kind}")
 result=f"Kandydaci jawnych danych dostępowych: {total}."
 if rows:result+="\n"+"\n".join(rows)
 if total>12:result+="\nLista skrócona do 12."
 return result+"\nNie pokazuję wartości. To ograniczone wzorce tekstowe (również przykłady mogą pasować), nie pełny audyt bezpieczeństwa. Niczego nie wysłałem ani nie zmieniłem."
def run(w,path):return report(read_bytes(w,path).decode('utf-8-sig'))
