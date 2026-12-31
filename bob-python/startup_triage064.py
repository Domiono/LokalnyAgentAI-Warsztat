"""Recognize everyday startup symptoms, choose actual local evidence and recheck follow-up."""
import re
from natural_chat import fold
from program_adapters import safe_path
from project_audit052 import read_bytes
from project_read import scrub
from python_lexical063 import scan
import godot_startup062 as godot,python_startup062 as py
HOLD="Nie potwierdziłem jednego punktu startowego. Wybierz folder projektu lub wskaż plik startowy."
ROOTS=("project.godot","main.py","app.py","__main__.py")
def request(text,a):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 t=re.sub(r"^(?:bob,? |prosze |pomoz mi |sprawdz(?: dlaczego)? |zobacz(?: dlaczego)? |dlaczego |czemu )+","",t)
 if re.fullmatch(r"(?:moja |moj )?(?:gra|aplikacja|program|projekt) (?:sie nie uruchamia|nie chce sie uruchomic|nie startuje|nie uruchamia sie|zamyka sie przy starcie|wywala sie przy starcie|nie wlacza sie)",t):return "start"
 if isinstance(a,dict) and a.get("kind")=="project_read" and a.get("scope")=="startup_triage064" and t in ("co najpierw poprawic","od czego zaczac","co mam teraz zrobic","co teraz poprawic","sprawdz ponownie","czy juz dziala"):return "follow"
 return None
def run(w,mode,target=None):
 roots=[]
 for p in ROOTS:
  try:
   if safe_path(w.root,p,must_exist=False).is_file():roots.append(p)
  except (OSError,ValueError):return HOLD
 if len(roots)!=1:return HOLD+(" Znalazłem: "+", ".join(roots)+"." if roots else "")
 entry=roots[0]
 with safe_path(w.root,entry).open("rb") as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError(HOLD)
 body=raw.decode("utf-8-sig")
 if any(scrub(l)!=l for l in body.splitlines()):return HOLD
 if entry=="project.godot":
  d={};report=godot.run(w,d);plain=sorted(p for p,uid in d["missing"] if not uid)
  other=sorted(p for p,uid in d["missing"] if uid)
  if plain and target is not None:target["asset"]=plain[0]
  if plain:next="Najpierw sprawdź brakującą ścieżkę startową: "+plain[0]+". Przywróć zasób lub potwierdź jego nową ścieżkę."
  elif other:next="Najpierw sprawdź UID zasobu: "+other[0]+". Nie zakładam, że zasób został usunięty."
  else:next="Nie potwierdziłem brakującej ścieżki startowej. Potrzebuję pierwszego błędu z logu Godot."
  prefix="Rozpoznałem Godot na podstawie project.godot."
 else:
  status,line,detail=scan(body);prefix="Rozpoznałem Python na podstawie "+entry+"."
  if status=="error":
   next=f"Najpierw sprawdź {entry}, wiersz {line}: {detail}.";report="Wykryłem problem z nawiasami lub napisem. Nie sprawdzałem dalszych importów."
  else:
   d={};report=py.run(w,entry,d)
   if d["unknown"]:next="Najpierw sprawdź deklarację zależności: "+d["unknown"][0]+". Nie potwierdziłem, że pakiet jest nieobecny na urządzeniu."
   else:next="Nie potwierdziłem brakującej deklaracji pakietu. Potrzebuję pierwszego błędu z logu Python."
   if status!="ok":report+="\nKontrola składni ograniczona."
 return prefix+"\n"+(report+"\n" if mode=="start" else "Ponownie odczytałem aktualny projekt.\n")+next+"\nNie uruchomiłem programu i nie zmieniłem plików."
def handle(chat,mode,a):
 key=chat.project_key()
 if mode=="follow" and a.get("project")!=key:return chat.result(HOLD)
 target={}
 try:answer=run(chat.s.w,mode,target)
 except (OSError,ValueError,TypeError,UnicodeError,KeyError):answer=HOLD
 anchor={"kind":"project_read","scope":"startup_triage064","project":key} if not answer.startswith(HOLD) else None
 if anchor and target.get("asset"):anchor["triage_asset064"]=target["asset"]
 return chat.result(answer,anchor=anchor)
