"""Private task checklist per project. No execution instructions or model training."""
import re,json,unicodedata
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
KEY="project_tasks062"
LIMIT=150000
BAD="Nie zmieniłem listy zadań projektu. Sprawdź numer, treść lub pojemność listy."
PRIVATE="Nie zapisuję danych dostępowych, adresów e-mail ani identyfikatorów w zadaniach."
def request(text):
 m=re.fullmatch(r"(?iu)(?:dodaj|zapisz)\s+zadanie\s+(?:do|dla)\s+(?:tego\s+)?projektu\s*:\s*(.+)",text.strip())
 if m:return "add",m[1]
 t=" ".join(fold(text).split()).rstrip(" .!?")
 if t in ("pokaz zadania projektu","co zostalo do zrobienia w projekcie","lista zadan projektu"):return "list",None
 m=re.fullmatch(r"(?:oznacz zadanie projektu ([0-9]{1,6}) jako zrobione|wznow zadanie projektu ([0-9]{1,6})|usun zadanie projektu ([0-9]{1,6}))",t)
 if m:
  for i,s in enumerate(m.groups()):
   if s is not None:return ("done","reopen","drop")[i],int(s)
 return None
def valid_note(v):
 return isinstance(v,str) and 1<=len(v)<=200 and v==v.strip() and not any(unicodedata.category(x) in ("Cc","Cf","Cs") for x in v) and not sensitive(v) and scrub(v)==v and "@" not in v
def load(raw):
 if not isinstance(raw,str) or len(raw)>LIMIT:raise ValueError(BAD)
 def pairs(items):
  x=dict(items)
  if len(x)!=len(items):raise ValueError(BAD)
  return x
 d=json.loads(raw,object_pairs_hook=pairs)
 if type(d)!=dict or len(d)>12:raise ValueError(BAD)
 for k,v in d.items():
  if not re.fullmatch(r"[a-f0-9]{64}",k) or type(v)!=dict or set(v)!={"next","rows"} or type(v["next"])!=int or not 1<=v["next"]<=1000000 or type(v["rows"])!=list or len(v["rows"])>20:raise ValueError(BAD)
  ids=[]
  for r in v["rows"]:
   if type(r)!=list or len(r)!=3 or type(r[0])!=int or not 1<=r[0]<v["next"] or not valid_note(r[1]) or type(r[2])!=bool:raise ValueError(BAD)
   ids.append(r[0])
  if ids!=sorted(set(ids)):raise ValueError(BAD)
 return d
def apply(raw,k,action,value):
 if not re.fullmatch(r"[a-f0-9]{64}",k):return None,BAD
 if action=="add" and not valid_note(value):return None,PRIVATE if isinstance(value,str) and (sensitive(value) or "@" in value or scrub(value)!=value) else BAD
 try:d=load(raw)
 except (ValueError,TypeError,RecursionError):return None,BAD
 block=d.get(k,{"next":1,"rows":[]});rows=block["rows"]
 if action=="list":
  out=[f"Zadania wybranego projektu: {sum(not r[2] for r in rows)} otwarte, {sum(r[2] for r in rows)} zakończone."]
  out.extend(f"• {r[0]}. {'[zrobione]' if r[2] else '[otwarte]'} {r[1]}" for r in rows)
  return None,"\n".join(out)+"\nTo lokalna lista, nie automatycznie wykonana praca."
 if action=="add":
  if len(rows)>=20 or (k not in d and len(d)>=12) or block["next"]>=1000000:return None,BAD
  if any(r[1].casefold()==value.casefold() for r in rows):return None,"Takie zadanie już jest na liście."
  num=block["next"];block["next"]+=1;rows.append([num,value,False]);d[k]=block
  answer=f"Dodałem zadanie projektu nr {num}. Nie uruchomiłem pracy."
 else:
  r=next((x for x in rows if x[0]==value),None)
  if r is None:return None,"Nie ma zadania o takim numerze w wybranym projekcie."
  if action=="drop":rows.remove(r);answer=f"Usunąłem zadanie projektu nr {value}. Pliki bez zmian."
  elif action in ("done","reopen"):r[2]=action=="done";answer=f"Zadanie projektu nr {value}: "+("zrobione (oznaczenie użytkownika)." if r[2] else "otwarte.")
  else:return None,BAD
 return json.dumps(d,ensure_ascii=False,separators=(",",":")),answer
def handle(chat,command):
 with chat.db:
  row=chat.db.execute("SELECT CASE WHEN length(cast(value AS blob))<=? THEN value END FROM chat_options WHERE name=?",(LIMIT,KEY)).fetchone()
  raw=row[0] if row else "{}"
  replacement,answer=apply(raw,chat.project_key(),*command)
  if replacement is not None:chat.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",(KEY,replacement))
 return answer
