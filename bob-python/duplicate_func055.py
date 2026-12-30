"""Find repeated top-level GDScript function declarations, not nested methods."""
import re
from collections import defaultdict
from project_audit052 import read_bytes
from project_read import scrub
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|znajdź|znajdz)\s+(?:powtórzone|powtorzone|zduplikowane)\s+funkcje\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.gd)[?!]?",text.strip())
 return m.group(1) if m else None
def report(source):
 if len(source)>80000 or ('-----BEGIN ' in source and 'PRIVATE KEY-----' in source):raise ValueError("limit")
 names=defaultdict(list);state=''
 for n,line in enumerate(source.splitlines(),1):
  if n>5000:raise ValueError("limit")
  if not state:
   m=re.match(r"^(?:static[ \t]+)?func[ \t]+([A-Za-z_][A-Za-z0-9_]{0,79})[ \t]*\(",line)
   if m:names[m[1]].append(n)
  i=0
  while i<len(line):
   c=line[i]
   if state:
    if c=='\\':i+=2;continue
    if line.startswith(state,i):i+=len(state);state='';continue
    i+=1;continue
   if c=='#':break
   if c in ("'",'"'):state=c*3 if line.startswith(c*3,i) else c;i+=len(state);continue
   i+=1
  if len(state)==1:raise ValueError("unsupported literal")
 if state:raise ValueError("unclosed")
 dup=[(name,lines) for name,lines in names.items() if len(lines)>1]
 answer=f"Powtórzone nazwy funkcji najwyższego poziomu: {len(dup)}. Rozpoznane deklaracje: {sum(map(len,names.values()))}."
 for name,lines in dup[:12]:
  if scrub(name)!=name or re.search(r'(?i)secret|token|password|credential|private_key',name):name='[ukryta nazwa]'
  answer+="\n• "+name+" — wiersze "+", ".join(map(str,lines[:12]))+(" i dalsze" if len(lines)>12 else "")
 if len(dup)>12:answer+="\nLista skrócona do 12 nazw."
 return answer+"\nTo tekstowe wykrywanie kandydatów; pomijam metody klas wewnętrznych. Nie uruchamiałem Godot ani nie zmieniałem pliku."
def run(w,path):return report(read_bytes(w,path).decode('utf-8-sig'))
