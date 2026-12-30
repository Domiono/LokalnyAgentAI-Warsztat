"""One snapshot, bounded numeric example table from explicit local CSV. Never executes code."""
import re,math
from csv_check053 import parse
from numeric_sample052 import evaluate
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)(?:przetestuj|sprawdź|sprawdz)\s+funkcj(?:ę|e)\s+([A-Za-z_][A-Za-z0-9_]{0,79})\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.(?:py|gd))\s+(?:według|wedlug|z)\s+(?:testów\s+|testow\s+)?(?:pliku\s+)?([A-Za-z0-9_./-]{1,160}\.csv)[?!]?",text.strip())
 return m.groups() if m else None
def table(text):
 choices=[]
 for sep in (",",";","\t"):
  try:rows=parse(text,sep)
  except ValueError:continue
  if not rows or len(rows)<2 or len(rows)>21 or not 2<=len(rows[0])<=5:continue
  if rows[0]!=["arg"+str(i) for i in range(1,len(rows[0]))]+["expected"]:continue
  choices.append(rows)
 if len(choices)!=1:raise ValueError("header")
 out=[]
 for row in choices[0][1:]:
  if len(row)!=len(choices[0][0]):raise ValueError("width")
  values=[]
  for cell in row:
   v=cell.strip()
   if not re.fullmatch(r"-?\d+(?:[.,]\d+)?",v) or len(v)>30:raise ValueError("number")
   x=float(v.replace(",","."))
   if not math.isfinite(x) or abs(x)>1e9:raise ValueError("bound")
   values.append(x)
  out.append((values[:-1],values[-1]))
 return out
def report(source,text,fn,path):
 rows=table(text);ok=bad=unknown=0;details=[]
 for index,(args,want) in enumerate(rows,2):
  value=evaluate(source,(fn,path,args,want))
  if value is None:unknown+=1;details.append(f"• rekord {index}: niepotwierdzony")
  elif math.isclose(value,want,rel_tol=1e-9,abs_tol=1e-9):ok+=1
  else:bad+=1;details.append(f"• rekord {index}: wynik {value:.9g}, oczekiwany {want:.9g}")
 out=f"Testy z CSV: {len(rows)}; zgodne {ok}, niezgodne {bad}, niepotwierdzone {unknown}."
 if details:out+="\n"+"\n".join(details[:8])
 if len(details)>8:out+="\nLista skrócona."
 return out+"\nJedna odczytana wersja funkcji; tylko obsługiwany prosty return arytmetyczny. Nie uruchamiałem kodu ani formuł i nie zmieniłem plików."
def run(w,req):
 fn,path,csv=req;source=w.read(path);p=safe_path(w.root,csv,{".csv"})
 with p.open("rb") as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError("limit")
 return report(source,raw.decode("utf-8"),fn,path)
