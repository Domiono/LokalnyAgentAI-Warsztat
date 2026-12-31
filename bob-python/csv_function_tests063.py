"""Run up to 100 explicit numeric CSV examples on a bounded return-expression evaluator."""
import re
from project_audit052 import read_bytes
from program_adapters import safe_path
from csv_check053 import parse
import function_probe059 as probe
BAD="Nie potwierdziłem testów CSV. Wymagam jednego prostego return w .py/.gd, nagłówki zgodne z argumentami funkcji oraz expected lub wynik, 1–100 liczbowych wierszy. Nie uruchamiam projektu."
def request(t):
 m=re.fullmatch(r"(?iu)(?:przetestuj|sprawdź|sprawdz)\s+funkcj[ęe]\s+w\s+pliku\s+("+probe.PATH+r")\s+z\s+testami\s+(?:z\s+pliku\s+)?([A-Za-z0-9_./-]{1,140}\.csv)[?!]?",t.strip())
 return m.groups() if m else None
def cases(text,params):
 if len(text)>80000:raise ValueError(BAD)
 valid=[]
 for sep in (",",";","\t"):
  try:rows=parse(text,sep)
  except ValueError:continue
  if not rows or rows[0] not in [params+["expected"],params+["wynik"]] or not 2<=len(rows)<=101:continue
  out=[]
  for row in rows[1:]:
   if len(row)!=len(params)+1 or any(not re.fullmatch(r"-?[0-9]{1,8}(?:[.,][0-9]{1,6})?",x.strip()) for x in row):break
   out.append([float(x.strip().replace(",",".")) for x in row])
  else:valid.append(out)
 if len(valid)!=1:raise ValueError(BAD)
 return valid[0]
def report(path,source,csv):
 if not probe.safe(path):raise ValueError(BAD)
 f=probe.Function(source,path.lower().endswith(".gd"));rows=cases(csv,[p[0] for p in f.params])
 correct=wrong=zero=unknown=0;issues=[]
 for i,row in enumerate(rows,2):
  try:
   got=f.call(tuple(row[:-1]));expected=row[-1]
   if abs(got-expected)<=1e-8:correct+=1
   else:wrong+=1;issues.append(f"Rekord {i}: wynik {probe.fmt(got)}, oczekiwano {probe.fmt(expected)}.")
  except probe.ZeroDivisor:zero+=1;issues.append(f"Rekord {i}: dzielenie przez zero.")
  except (ValueError,TypeError,ArithmeticError):unknown+=1;issues.append(f"Rekord {i}: niepotwierdzony wynik.")
 out=[f"Testy CSV wyrażenia return: {correct}/{len(rows)} zaliczone; błędne wyniki {wrong}; dzielenie przez zero {zero}; niepotwierdzone {unknown}."]
 out.extend(issues[:10])
 if len(issues)>10:out.append("Pokazuję pierwszych 10 niezaliczonych rekordów.")
 out.append("To test ograniczonego wzoru liczbowego, nie wykonanie całej funkcji ani projektu. Nie zmieniłem plików i nie zapisałem historii testów.")
 return "\n".join(out)
def handle(chat,cmd):
 path,csv=cmd
 try:
  p=safe_path(chat.s.w.root,csv,{".csv"})
  with p.open("rb") as f:raw=f.read(80001)
  if len(raw)>80000:raise ValueError(BAD)
  return chat.result(report(path,read_bytes(chat.s.w,path).decode("utf-8"),raw.decode("utf-8-sig")),anchor={"kind":"project_read","project":chat.project_key()})
 except (OSError,ValueError,TypeError,UnicodeError,ArithmeticError):return chat.result(BAD)
