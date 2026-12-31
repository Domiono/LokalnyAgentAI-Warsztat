"""Recheck the actual Godot start dependency plan; never equate absence with repair."""
import json,re
import godot_startup062 as startup,project_tasks062 as tasks
from natural_chat import fold
HOLD="Nie potwierdziłem postępu planu startu Godot. Sprawdź wybrany projekt."
PLAIN="Przywróć brakujący zasób startowy: "
UID="Sprawdź UID i przywróć odwołanie: "
def request(t):
 t=" ".join(fold(t).split()).rstrip(" .!?")
 if t in ("sprawdz postep naprawy startu godot","czy naprawa startu godot jest skonczona"):return "review"
 if t in ("oznacz przywrocone zasoby startowe godot","zaktualizuj plan naprawy startu godot"):return "mark"
def prepare(raw,key,details,mode):
 try:
  if mode not in ("review","mark") or not re.fullmatch(r"[a-f0-9]{64}",key):return None,HOLD
  d=tasks.load(raw);block=d.get(key,{"rows":[]});rows=block["rows"]
  present=set(details["present"]);missing={path for path,uid in details["missing"]}
  counts=[0,0,0,0];lines=[];changed=0
  for row in rows:
   label=row[1];prefix=PLAIN if label.startswith(PLAIN) else UID if label.startswith(UID) else None
   if prefix is None:continue
   path=label[len(prefix):]
   if not re.fullmatch(r"[A-Za-z0-9_./-]{1,160}",path):continue
   if path in missing:status=1
   elif prefix==PLAIN and path in present:status=0
   else:status=2
   counts[status]+=1
   if mode=="mark" and status==0 and not row[2]:row[2]=True;changed+=1
   if status==1 and row[2]:counts[3]+=1
   lines.append(f"• {row[0]}. {path}: "+("ścieżka obecna i osiągalna" if status==0 else "nadal brak" if status==1 else "niepotwierdzony (np. brak odwołania lub UID)")+"; "+("zrobione" if row[2] else "otwarte"))
  msg=f"Postęp planu startu Godot: obecne {counts[0]}, nadal brak {counts[1]}, niepotwierdzone {counts[2]}; nowe oznaczenia {changed}."
  if not lines:msg+=" Brak zapisanych zadań tego planu."
  msg+="\n"+"\n".join(lines)
  if counts[3]:msg+=f"\nUwaga: {counts[3]} zad. oznaczone jako zrobione nadal ma brakującą ścieżkę."
  if details["partial"]:msg+="\nAudyt częściowy; nie wszystkie zależności można potwierdzić."
  msg+="\nPotwierdzam tylko obecność osiągalnej ścieżki, nie poprawność zasobu ani działanie gry. Pozostałe statusy bez zmian; plików nie zmieniłem."
  return (json.dumps(d,ensure_ascii=False,separators=(",",":")) if changed else None),msg
 except (ValueError,TypeError,KeyError,RecursionError):return None,HOLD
def handle(chat,mode):
 try:
  details={};startup.run(chat.s.w,details);key=chat.project_key()
  with chat.db:
   row=chat.db.execute("SELECT CASE WHEN length(cast(value AS blob))<=? THEN value END FROM chat_options WHERE name=?",(tasks.LIMIT,tasks.KEY)).fetchone()
   raw=row[0] if row else "{}"
   result,answer=prepare(raw,key,details,mode)
   if result is not None:chat.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",(tasks.KEY,result))
  return answer
 except (OSError,ValueError,TypeError,UnicodeError):return HOLD
