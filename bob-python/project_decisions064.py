"""Private, file-bound design decisions with freshness checks; never execute notes."""
import hashlib,json,re
from natural_chat import fold
from project_checkpoint062 import safe
from project_tasks062 import valid_note
from project_read import scrub
from project_audit052 import read_bytes
KEY="project_decisions064"
BAD="Nie zapisałem ustalenia. Wybierz dostępny plik kodu i krótki opis bez danych dostępowych."
def request(text):
 m=re.fullmatch(r"(?iu)(?:zapamiętaj|zapamietaj|zapisz) (?:ustalenie|decyzję|decyzje) (?:projektu )?dla pliku ([A-Za-z0-9_./-]{1,160})\s*:\s*(.+)",text.strip())
 if m:return "save",m[1],m[2]
 m=re.fullmatch(r"(?iu)(?:usuń|usun) ustalenie dla pliku ([A-Za-z0-9_./-]{1,160})[?!]?",text.strip())
 if m:return "drop",m[1],None
 if " ".join(fold(text).split()).rstrip(" .!?") in ("co ustalilismy w projekcie","pokaz ustalenia projektu","sprawdz ustalenia projektu"):return "list",None,None
 return None
def digest(read,p):
 if not safe(p):raise ValueError(BAD)
 raw=read(p)
 if len(raw)>80000:raise ValueError(BAD)
 s=raw.decode("utf-8-sig")
 if "\0" in s or scrub(s)!=s:raise ValueError(BAD)
 return hashlib.sha256(raw).hexdigest()
def load(raw):
 if not isinstance(raw,str) or len(raw)>150000:raise ValueError(BAD)
 def pairs(v):
  d=dict(v)
  if len(v)!=len(d):raise ValueError(BAD)
  return d
 d=json.loads(raw,object_pairs_hook=pairs)
 if type(d)!=dict or len(d)>8:raise ValueError(BAD)
 for k,rows in d.items():
  if not re.fullmatch(r"[a-f0-9]{64}",k) or type(rows)!=dict or len(rows)>12:raise ValueError(BAD)
  for p,r in rows.items():
   if not safe(p) or type(r)!=list or len(r)!=2 or not valid_note(r[0]) or not isinstance(r[1],str) or not re.fullmatch(r"[a-f0-9]{64}",r[1]):raise ValueError(BAD)
 return d
def apply(raw,key,command,read):
 try:
  d=load(raw)
  if not re.fullmatch(r"[a-f0-9]{64}",key):raise ValueError(BAD)
  op,path,note=command;rows=d.get(key,{})
  if op=="list":
   out=[f"Ustalenia wybranego projektu: {len(rows)}."]
   for p,(n,h) in sorted(rows.items()):
    try:status="plik bez zmian" if digest(read,p)==h else "plik zmieniony; sprawdź ustalenie"
    except (OSError,ValueError,TypeError,UnicodeError):status="plik niedostępny lub niezweryfikowany"
    out.append(f"• {p} [{status}]: {n}")
   return None,"\n".join(out)+"\nLokalne decyzje użytkownika, nie dowód poprawnego działania ani polecenia do wykonania."
  if not safe(path):raise ValueError(BAD)
  if op=="save":
   if not valid_note(note) or (key not in d and len(d)>=8) or (path not in rows and len(rows)>=12):raise ValueError(BAD)
   rows[path]=[note,digest(read,path)]
   msg="Zapisałem ustalenie dla "+path+" i sumę bieżącego pliku. Kod bez zmian."
  elif op=="drop":
   if path not in rows:return None,"Brak ustalenia dla tego pliku."
   del rows[path];msg="Usunąłem lokalne ustalenie dla "+path+". Kod bez zmian."
  else:raise ValueError(BAD)
  if rows:d[key]=rows
  else:d.pop(key,None)
  return json.dumps(d,ensure_ascii=False,separators=(",",":")),msg
 except (OSError,ValueError,TypeError,UnicodeError,RecursionError):return None,BAD
def handle(chat,command):
 with chat.db:
  row=chat.db.execute("SELECT CASE WHEN length(cast(value AS blob))<=150000 THEN value END FROM chat_options WHERE name=?",(KEY,)).fetchone()
  raw=row[0] if row else "{}"
  replacement,answer=apply(raw,chat.project_key(),command,lambda p:read_bytes(chat.s.w,p))
  if replacement is not None:chat.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",(KEY,replacement))
 return answer
