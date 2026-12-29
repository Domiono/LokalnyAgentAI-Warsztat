"""Open a saved exact function candidate; bind to selected project and file bytes."""
import re,hashlib
from project_audit052 import read_bytes,safe_label
from project_read import scrub
def request(text):
 m=re.fullmatch(r"(?iu)(?:pokaż|pokaz|odczytaj)\s+(?:funkcję|funkcje|definicję|definicje)\s+(?:nr\.?\s*)?([0-9]{1,2})[?!]?",text.strip())
 if m:return int(m[1])
 if re.fullmatch(r"(?iu)(?:pokaż|pokaz|odczytaj)\s+(?:tę|te|tą|ta)\s+funkcj(?:ę|e)[?!]?",text.strip()):return 0
 return None
def preview(w,anchor,project,index):
 if not isinstance(anchor,dict) or anchor.get("kind")!="project_read" or anchor.get("project")!=project or not isinstance(anchor.get("symbol_candidates"),list):
  return "Najpierw wyszukaj deklarację funkcji w wybranym projekcie."
 rows=anchor["symbol_candidates"]
 if index==0:
  if len(rows)!=1:return "Wybierz numer funkcji z listy albo ponów wyszukiwanie."
  index=1
 if not 1<=index<=min(12,len(rows)):return "Nie ma takiego numeru na liście deklaracji."
 try:
  item=rows[index-1];path=item["path"];line=item["line"];raw=read_bytes(w,path)
  if hashlib.sha256(raw).hexdigest()!=item["sha"]:return "Plik zmienił się od wyszukiwania. Wyszukaj funkcję ponownie."
  source=raw.decode("utf-8-sig")
  if "-----BEGIN " in source and "PRIVATE KEY-----" in source:raise ValueError()
  lines=source.splitlines()
  if not isinstance(line,int) or not 1<=line<=len(lines):raise ValueError()
  head=lines[line-1];indent=len(head)-len(head.lstrip(" \t"))
  end=line
  for i in range(line,min(len(lines),line+11)):
   row=lines[i]
   if row.strip() and len(row)-len(row.lstrip(" \t"))<=indent:break
   end=i+1
  shown=[]
  for i in range(line-1,end):
   row=scrub(lines[i]);shown.append(f"{i+1}: {row[:180]}")
  return f"Podgląd deklaracji nr {index}: {safe_label(path)}:{line} (do 12 wierszy, bez zmian).\n"+"\n".join(shown)+"\nOgraniczony odczyt, nie pełna analiza funkcji."
 except (KeyError,TypeError,ValueError,OSError,UnicodeError):
  return "Nie potwierdziłem zapisanego położenia deklaracji. Wyszukaj funkcję ponownie."
