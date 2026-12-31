"""One-snapshot read then proposed deterministic repair, never auto-applied."""
import re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from file_diagnosis056 import request as diagnose_request,report
from project_audit052 import read_bytes
from program_adapters import safe_path
from agent import digest
import credential_check055,json_dedup056,json_trailing054,bounded_repair052,function_probe059

LEAD=re.compile(r"(?iu)^najpierw\s*[:,]?\s+")
SPLIT=re.compile(r"(?iu)\s*,?\s+(?:(?:a\s+)?potem|nast(?:ę|e)pnie|p(?:ó|o)(?:ź|z)niej)\s+")
CHOICE=re.compile(r"^(?:zaproponuj|przygotuj|pokaz) (?:(?:mi )?(?:bezpieczna |mozliwa )?poprawke|propozycje (?:poprawki|naprawy))(?: (?:bez zapisu|do zatwierdzenia))?[.!?]*$")
HOLD="Nie rozpocząłem diagnozy z propozycją: wskaż jeden lokalny plik i poproś o propozycję poprawki bez zapisu. Nie zmieniam pliku."
NONE="Nie potwierdziłem jednej bezpiecznej poprawki. Nie zmieniłem pliku; podaj dokładniej oczekiwane zachowanie."
PENDING="Najpierw zapisz lub odrzuć bieżącą propozycję."
SECRET="Odczyt wskazuje możliwe dane dostępowe. Nie pokazuję wartości i nie tworzę propozycji."
def request(text):
 if not isinstance(text,str) or not LEAD.match(text):return None
 parts=SPLIT.split(LEAD.sub("",text,count=1))
 if len(parts)<2 or not re.match(r"^(?:zaproponuj|przygotuj|pokaz)\b",fold(parts[1])):return None
 if len(parts)!=2 or len(text)>400 or sensitive(text) or scrub(text)!=text or not CHOICE.fullmatch(fold(parts[1])):return ""
 return diagnose_request(parts[0]) or ""
def candidate(path,source):
 if not credential_check055.report(source).startswith("Kandydaci jawnych danych dostępowych: 0.") or sensitive(source) or scrub(source)!=source:return None,SECRET
 if path.lower().endswith(".json"):
  results=[]
  for fn,why in ((json_dedup056.repair,"Usuwam tylko identyczne wcześniejsze wpisy JSON; ostatnie wartości pozostają."),(json_trailing054.repair,"Usuwam wyłącznie końcowe przecinki; wynik przechodzi ścisłą kontrolę JSON.")):
   try:
    next,count=fn(source)
    if count:results.append((next,why))
   except (ValueError,TypeError,ArithmeticError,RecursionError):pass
  return results[0] if len(results)==1 else (None,NONE)
 c=bounded_repair052.candidate("mean",source,path.lower().endswith(".gd"))
 if not c:return None,NONE
 i,replacement=c;rows=source.splitlines(keepends=True);old=rows[i]
 rows[i]=old[:len(old)-len(old.lstrip(" \t"))]+replacement+("\r\n" if old.endswith("\r\n") else "\n" if old.endswith("\n") else "")
 next="".join(rows)
 return next,"Średnia wymaga sumy przed dzieleniem. "+function_probe059.verify("mean",path,source,next)
def handle(chat,text,path):
 chat.add("user",text if not sensitive(text) and scrub(text)==text else "[Nieprawidłowy zakres diagnozy z propozycją]")
 if not path:return chat.result(HOLD)
 if chat.s.w.pending or chat.s.w.groups:return chat.result(PENDING)
 try:
  safe_path(chat.s.w.root,path,{".json",".gd",".py"})
  raw=read_bytes(chat.s.w,path);source=raw.decode("utf-8")
  observed=report(path,source);next,why=candidate(path,source)
  if next is None:return chat.result(observed+"\n"+why)
  if read_bytes(chat.s.w,path)!=raw:raise ValueError("changed")
  p=chat.s.w.propose(path,next,expected=digest(source.replace("\r\n","\n").replace("\r","\n")))
  import hashlib
  chat.s.w.pending[p["proposal"]]["exact_old"]=hashlib.sha256(raw).hexdigest()
  return chat.result(observed+"\n"+why+"\nPrzygotowałem propozycję po diagnozie. Plik nadal niezmieniony; zatwierdź zapis.")
 except (ValueError,OSError,TypeError,UnicodeError,ArithmeticError,RecursionError):return chat.result(NONE)
