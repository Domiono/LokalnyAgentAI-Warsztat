"""Turn confirmed startup dependency gaps into a persistent local project checklist."""
import json,re
import godot_startup062 as startup,project_tasks062 as tasks
from natural_chat import fold
HOLD="Nie zapisałem planu naprawy. Sprawdź folder projektu, pojemność listy i poprawność ścieżek."
def request(t):
 return " ".join(fold(t).split()).rstrip(" .!?") in ("zapisz plan naprawy startu godot","zaplanuj naprawe startu godot","dodaj zadania naprawy startu godot")
def notes(details):
 result=[];omitted=0
 for path,uid in details["missing"]:
  label="Sprawdź UID i przywróć odwołanie: "+path if uid else "Przywróć brakujący zasób startowy: "+path
  if len(result)>=10 or not re.fullmatch(r"[A-Za-z0-9_./-]{1,160}",path) or not tasks.valid_note(label):omitted+=1;continue
  result.append(label)
 return result,omitted
def prepare(raw,key,details):
 try:
  d=tasks.load(raw);labels,omitted=notes(details)
  existing={r[1].casefold() for r in d.get(key,{"rows":[]})["rows"]}
  changed=raw;added=repeat=0
  for label in labels:
   if label.casefold() in existing:repeat+=1;continue
   new,_=tasks.apply(changed,key,"add",label)
   if new is None:return None,HOLD
   changed=new;added+=1;existing.add(label.casefold())
  answer=f"Plan naprawy startu Godot: dodane zadania {added}, już na liście {repeat}, pominięte {omitted}."
  if not labels:answer+=" Nie mam odpowiednich potwierdzonych braków do zapisania."
  if details["partial"] or omitted:answer+=" Analiza niepełna; nie oznacza, że innych błędów nie ma."
  answer+=" Wpisy istniejące zachowałem, także ich status. Pokaż zadania projektu, aby je przejrzeć. Pliki bez zmian; niczego nie uruchomiłem."
  return changed if added else None,answer
 except (ValueError,TypeError,KeyError,RecursionError):return None,HOLD
def handle(chat):
 try:
  details={};startup.run(chat.s.w,details)
  key=chat.project_key()
  with chat.db:
   row=chat.db.execute("SELECT CASE WHEN length(cast(value AS blob))<=? THEN value END FROM chat_options WHERE name=?",(tasks.LIMIT,tasks.KEY)).fetchone()
   raw=row[0] if row else "{}"
   result,answer=prepare(raw,key,details)
   if result is not None:chat.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",(tasks.KEY,result))
  return answer
 except (OSError,ValueError,TypeError,UnicodeError):return HOLD
