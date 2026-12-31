"""Explicitly import a bounded numeric CSV into project-local regression memory."""
import re,sqlite3
from program_adapters import safe_path
from project_audit052 import read_bytes
from function_probe059 import Function,safe
from csv_function_tests063 import cases
import example_memory059 as memory
BAD="Nie zapisałem testów CSV. Wybierz 1–12 liczbowych przykładów z nagłówkami argumentów funkcji oraz expected/wynik. Kod i pamięć bez zmian."
def request(text):
 m=re.fullmatch(r"(?iu)(?:zapamiętaj|zapamietaj|zapisz|zaimportuj)\s+testy\s+(?:funkcji\s+)?w\s+pliku\s+([A-Za-z0-9_./-]{1,140}\.(?:py|gd))\s+z\s+pliku\s+([A-Za-z0-9_./-]{1,140}\.csv)[?!]?",text.strip())
 return m.groups() if m else None
def handle(chat,cmd):
 path,csv=cmd;w=chat.s.w
 try:
  if not safe(path):raise ValueError(BAD)
  p=safe_path(w.root,csv,{".csv"})
  def read():
   with p.open("rb") as f:raw=f.read(80001)
   if len(raw)>80000:raise ValueError(BAD)
   return raw
  data=read();source=read_bytes(w,path).decode("utf-8")
  f=Function(source,path.lower().endswith(".gd"));rows=cases(data.decode("utf-8-sig"),[p[0] for p in f.params])
  if len(rows)>12:raise ValueError(BAD)
  project=chat.project_key()
  row=chat.db.execute("SELECT substr(value,1,32769) FROM chat_options WHERE name=?",(memory.KEY,)).fetchone();raw=row[0] if row else "{}"
  answer,value=memory.apply(raw,project,"save",path,rows,source)
  if chat.project_key()!=project or read_bytes(w,path).decode("utf-8")!=source or read()!=data:return memory.STALE
  if value is not None:
   with chat.db:
    if row:count=chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(value,memory.KEY,raw)).rowcount
    else:count=chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(memory.KEY,value)).rowcount
    if count!=1:return memory.STALE
  if answer.startswith("Zapamiętałem"):answer+=" Przykłady z CSV zapisałem w pamięci tego projektu; to nie trening wag modelu. Pliki bez zmian."
  return answer
 except sqlite3.Error:return "Nie potwierdziłem zapisu testów. Sprawdź wolne miejsce."
 except (ValueError,TypeError,KeyError,OSError,ArithmeticError,UnicodeError,RecursionError):return BAD
