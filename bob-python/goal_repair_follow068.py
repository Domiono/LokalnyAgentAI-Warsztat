"""From a verified local finding to one independently checked review-only draft."""
import hashlib,re
from pathlib import Path
from natural_chat import fold
from goal_conclusion068 import interpret
from personal_memory import sensitive
from project_read import scrub
from program_adapters import safe_path
from project_audit052 import read_bytes
from agent import digest
import credential_check055,json_dedup056,json_keys052
MARKER="goal_repair_follow068"
CHOICES="repair_choices068"
HOLD="Nie potwierdziłem, że chodzi o konkretny wcześniejszy wynik. Niczego nie zmieniłem."
PARTIAL="Plan ma niepotwierdzone kroki. Najpierw wznów lub odrzuć go; nie przygotowuję poprawki na podstawie niepełnego zakresu."
PENDING="Najpierw zapisz lub odrzuć bieżącą propozycję."
AMBIG="Nie mogę bezpiecznie wybrać jednej poprawki. Który wynik masz na myśli?"
UNSUPPORTED="Nie mam potwierdzonej automatycznej poprawki dla tej usterki. Nie wybrałem za Ciebie wartości ani nie zmieniłem pliku."
STALE="Aktualny wynik różni się od wcześniejszego odczytu albo plik nie jest dostępny. Ponów sprawdzenie; niczego nie zapisałem."
DIFFERENT="Powtórzone klucze mają różne lub nieobsługiwane wartości albo złożoną strukturę. Nie wiem, którą wartość zachować. Nie przygotowałem poprawki; niczego nie zapisałem."
ACTION=re.compile(r"(?:no to |to |w takim razie |prosze |teraz |a teraz )?(?:(?:popraw|napraw)(?: to| ten blad| te usterke| ten problem| powtorzone klucze| duplikaty kluczy)?|(?:sprobuj|mozesz) (?:to )?(?:poprawic|naprawic)(?: to)?|(?:przygotuj|zaproponuj|pokaz) (?:mi )?(?:bezpieczna )?(?:poprawke|propozycje (?:poprawki|naprawy))(?: do zatwierdzenia| bez zapisu)?)")
OFFER=re.compile(r"(?:a )?(?:co (?:mozesz|mozna|da sie) zrobic(?: z tym (?:bledem|problemem)| z tymi (?:bledami|problemami)| z tym)?|czy (?:da sie|mozna) (?:to )?(?:naprawic|poprawic)|jak (?:mozemy|mozna) (?:to )?(?:naprawic|poprawic))")
MIXED=re.compile(r"^(?:(?:no to|to|w takim razie|prosze|teraz|a teraz) )?(?:(?:popraw|napraw)(?: to| ten blad| te usterke| ten problem)?|(?:przygotuj|zaproponuj) (?:mi )?(?:bezpieczna )?poprawke)\b.*\b(?:i|potem|nastepnie|oraz)\s+\w+")
# If a recognized contextual follow-up has extra clauses, hold rather than
# letting a different router invent authorization for the additional action.
CONTEXT_PREFIX=re.compile(r"^(?:(?:no to|to|w takim razie|prosze|teraz|a teraz) (?:popraw|napraw)\b|(?:popraw|napraw) (?:to|ten blad|te usterke|ten problem|powtorzone klucze|duplikaty kluczy)\b|(?:przygotuj|zaproponuj|pokaz) (?:mi )?(?:bezpieczna )?(?:poprawke|propozycje (?:poprawki|naprawy))\b|(?:sprobuj|mozesz) (?:to )?(?:poprawic|naprawic)(?: to)?\b)")
def request(text,a):
 if not isinstance(text,str) or len(text)>180:return None
 t=' '.join(fold(text).split()).rstrip(' .!?')
 if ACTION.fullmatch(t):return ('json' if 'klucze' in t or 'kluczy' in t else 'action',None)
 if OFFER.fullmatch(t):return ('offer',None)
 if MIXED.search(t) or CONTEXT_PREFIX.search(t):return ('hold',None)
 if isinstance(a,dict) and CHOICES in a:
  m=re.fullmatch(r'(?:wybieram |wybierz |opcja |numer )?([1-6])',t)
  if m:return ('choose',int(m[1]))
 return None
def findings(steps,reports):
 out=[]
 for s,r in zip(steps,reports):
  priority,fact,meaning=interpret(s.kind,s.path,r)
  if priority>0:
   m=re.match(re.escape(s.path)+r": Powtórzone klucze w tych samych obiektach JSON: ([0-9]+)[.]",r) if s.kind=="json" else None
   count=int(m[1]) if m else 0
   out.append((s.path,s.kind,count,fact,meaning))
 return out
def choices(rows):return [[p,k,n] for p,k,n,_,_ in rows]
def preview(rows):
 return "; ".join(f"{i}. {f} "+("Mogę sprawdzić, czy da się bezpiecznie usunąć identyczne wpisy." if n else meaning) for i,(p,k,n,f,meaning) in enumerate(rows,1))
def snapshot(source,count):
 if type(count) is not int or count<1 or count>10000:raise ValueError(STALE)
 observed=f"Powtórzone klucze w tych samych obiektach JSON: {count}. Odczytniki mogą zachować tylko ostatnią wartość."
 if json_keys052.check(source)!=observed:raise ValueError(STALE)
 if sensitive(source) or scrub(source)!=source or not credential_check055.report(source).startswith("Kandydaci jawnych danych dostępowych: 0."):raise ValueError("Odczyt wskazuje możliwe dane dostępowe. Nie pokazuję wartości i nie tworzę propozycji.")
 try:next,removed=json_dedup056.repair(source)
 except (ValueError,TypeError,ArithmeticError,RecursionError):raise ValueError(DIFFERENT)
 if removed!=count or json_keys052.check(next)!="Powtórzone klucze w tych samych obiektach JSON: 0.":raise ValueError(DIFFERENT)
 return next
def _hash(raw):return hashlib.sha256(raw).hexdigest()
def stage(chat,path,count,a):
 if chat.s.w.pending or chat.s.w.groups:return chat.result(PENDING,anchor=a)
 try:
  safe_path(chat.s.w.root,path,{".json"});raw=read_bytes(chat.s.w,path);src=raw.decode("utf-8")
  next=snapshot(src,count);project=chat.project_key()
  if raw!=read_bytes(chat.s.w,path):raise ValueError(STALE)
  created=chat.s.w.propose(path,next,expected=digest(src.replace("\r\n","\n").replace("\r","\n")))
  row=chat.s.w.pending[created["proposal"]]
  try:
   if raw!=read_bytes(chat.s.w,path) or project!=chat.project_key():raise ValueError(STALE)
  except (ValueError,OSError):
   chat.s.w.pending.pop(created["proposal"],None);raise ValueError(STALE)
  row["exact_old"]=_hash(raw);row[MARKER]={"project":project,"path":path,"source":_hash(raw),"candidate":_hash(next.encode("utf-8")),"count":count}
  return chat.result(f"Sprawdziłem aktualny {path}. Identyczne wpisy do usunięcia: {count}; nie trzeba wybierać innej wartości. Po poprawce powtórzonych kluczy: 0. Przygotowałem lokalną propozycję do zatwierdzenia. Plik bez zmian.")
 except ValueError as e:return chat.result(str(e) if str(e) in (STALE,DIFFERENT,"Odczyt wskazuje możliwe dane dostępowe. Nie pokazuję wartości i nie tworzę propozycji.") else STALE,anchor=a)
 except (OSError,TypeError,UnicodeError,ArithmeticError,RecursionError):return chat.result(STALE,anchor=a)
def verify(chat,row):
 if MARKER not in row:return
 marker=row.get(MARKER)
 try:
  if not isinstance(marker,dict) or set(marker)!={"project","path","source","candidate","count"} or marker["project"]!=chat.project_key() or marker["path"]!=row.get("path"):raise ValueError
  safe_path(chat.s.w.root,marker["path"],{".json"});raw=read_bytes(chat.s.w,marker["path"])
  if _hash(raw)!=marker["source"] or row.get("exact_old")!=marker["source"]:raise ValueError
  next=snapshot(raw.decode("utf-8"),marker["count"])
  if next!=row["text"] or _hash(next.encode())!=marker["candidate"]:raise ValueError
 except (ValueError,TypeError,KeyError,OSError,UnicodeError,ArithmeticError,RecursionError):raise ValueError(STALE)
def handle(chat,a,mode,steps,reports):
 if len(reports)!=len(steps):return chat.result(PARTIAL,anchor=a)
 rows=findings(steps,reports);kind,index=mode
 if kind=="hold":return chat.result("Nie wykonuję połączonej naprawy i dodatkowej akcji. Mogę przygotować samą lokalną propozycję do zatwierdzenia.",anchor=a)
 if not rows:return chat.result("W tych ograniczonych pomiarach nie potwierdziłem konkretnej usterki do naprawy. Nie będę zmieniał plików na próbę.",anchor=a)
 if kind=="offer":return chat.result("Mogę działać na podstawie tych wyników: "+preview(rows)+". Niczego jeszcze nie odczytałem ponownie ani nie zmieniłem.",anchor={**a,CHOICES:choices(rows)})
 if kind=="json":rows=[r for r in rows if r[2]>0]
 if not rows:return chat.result(UNSUPPORTED,anchor=a)
 if not any(r[2] for r in rows):return chat.result(UNSUPPORTED+" "+preview(rows),anchor=a)
 if kind=="choose":
  stored=a.get(CHOICES)
  if stored!=choices(rows):
   subset=[r for r in rows if r[2]>0]
   if stored!=choices(subset):return chat.result(HOLD,anchor=a)
   rows=subset
  if not 1<=index<=len(rows):return chat.result(HOLD,anchor=a)
  rows=[rows[index-1]]
 elif len(rows)>1:return chat.result(AMBIG+" "+preview(rows)+". Nie odczytałem ponownie plików.",anchor={**a,CHOICES:choices(rows)})
 path,tool,count,_,meaning=rows[0]
 if not count:return chat.result(UNSUPPORTED+" "+meaning,anchor=a)
 return stage(chat,path,count,a)
