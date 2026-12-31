"""Compare a pending arithmetic patch against identical explicit CSV cases."""
import re
from csv_function_tests063 import cases
from function_probe059 import Function,safe,fresh,NO_PATCH,STALE
from project_audit052 import read_bytes
from program_adapters import safe_path
BAD="Nie potwierdziłem porównania poprawki z CSV. Potrzebuję jednego prostego wzoru i zgodnych nagłówków. Nie zmieniłem plików."
def request(text):
 m=re.fullmatch(r"(?iu)(?:przetestuj|sprawdź|sprawdz|porównaj|porownaj)\s+poprawk[ęe]\s+z\s+testami\s+(?:z\s+pliku\s+)?([A-Za-z0-9_./-]{1,140}\.csv)[?!]?",text.strip())
 return m.group(1) if m else None
def compare(path,old,new,csv):
 if not safe(path):raise ValueError(BAD)
 gd=path.lower().endswith(".gd");a,b=Function(old,gd),Function(new,gd)
 if (a.name,a.params,a.ret)!=(b.name,b.params,b.ret):raise ValueError(BAD)
 rows=cases(csv,[p[0] for p in a.params])
 def ok(f,row):
  try:return abs(f.call(tuple(row[:-1]))-row[-1])<=1e-8
  except (ValueError,TypeError,ArithmeticError):return None
 before=after=improved=regress=uncertain=0;bad=[]
 for i,row in enumerate(rows,2):
  x,y=ok(a,row),ok(b,row)
  before+=x is True;after+=y is True
  if x is None or y is None:uncertain+=1
  if x is not True and y is True:improved+=1
  if x is True and y is not True:regress+=1;bad.append(str(i))
 out=f"Testy poprawki {path}: przed {before}/{len(rows)}, po {after}/{len(rows)}; poprawione {improved}; regresje {regress}; niepotwierdzone {uncertain}."
 if bad:out+=" Regresje w rekordach "+", ".join(bad[:10])+(" i dalszych." if len(bad)>10 else ".")
 if regress or uncertain or after<len(rows):out+=" Nie zalecam zapisu na podstawie tych testów."
 return out+" Sprawdziłem ten sam ograniczony wzór; nie uruchomiłem projektu ani nie zapisałem poprawki."
def handle(chat,csv):
 w=chat.s.w
 if len(w.pending)!=1 or w.groups:return chat.result(NO_PATCH)
 row=next(iter(w.pending.values()));path=row["path"]
 try:
  if not safe(path) or not fresh(w,row):return chat.result(STALE)
  p=safe_path(w.root,csv,{".csv"})
  def read():
   with p.open("rb") as f:raw=f.read(80001)
   if len(raw)>80000:raise ValueError(BAD)
   return raw
  data=read();old=read_bytes(w,path)
  answer=compare(path,old.decode("utf-8"),row["text"],data.decode("utf-8-sig"))
  if not fresh(w,row) or read_bytes(w,path)!=old or read()!=data:return chat.result(STALE)
  return chat.result(answer)
 except (OSError,ValueError,TypeError,ArithmeticError):return chat.result(BAD)
