"""Prioritize changed code by actual current Godot startup reachability, without execution."""
import re
from natural_chat import fold
import project_checkpoint062 as cp,godot_startup062 as startup
BAD="Nie potwierdziłem wpływu zmian na start Godot. Sprawdź projekt i zapisany punkt kontrolny."
def request(t):
 return " ".join(fold(t).split()).rstrip(" .!?") in ("ktore zmiany kodu wplywaja na start godot","sprawdz wplyw zmian kodu na start godot")
def report(raw,key,now,detail):
 try:
  if not re.fullmatch(r"[a-f0-9]{64}",key):return BAD
  stored=cp.load(raw)
  if key not in stored:return cp.MISSING
  old=stored[key];added=set(now)-set(old);removed=set(old)-set(now);changed={p for p in set(old)&set(now) if old[p]!=now[p]}
  missing={p for p,uid in detail["missing"]};present=set(detail["present"])
  affected=sorted((added|changed)&present);broken=sorted(removed&missing)
  unconfirmed=sorted((added|removed|changed)-set(affected)-set(broken))
  out=[f"Wpływ zmian kodu na start Godot: osiągalne dodane/zmienione {len(affected)}, usunięte z brakującym odwołaniem {len(broken)}, pozostałe niepotwierdzone {len(unconfirmed)}."]
  for title,paths in (("Sprawdź po zmianie",affected),("Przywróć lub popraw odwołanie",broken),("Niepotwierdzony wpływ",unconfirmed)):
   if paths:out.append(title+": "+", ".join(paths[:10])+(" (+ kolejne)" if len(paths)>10 else ""))
  if detail["partial"]:out.append("Analiza zależności częściowa.")
  out.append("To priorytet testów na podstawie bieżących jawnych zależności i sum kodu, nie dowód przyczyny. Nie sprawdza zmian scen, tekstur ani zależności dynamicznych. Punkt kontrolny i pliki bez zmian, niczego nie uruchomiłem.")
  return "\n".join(out)
 except (ValueError,TypeError,KeyError,RecursionError):return BAD
def handle(chat):
 try:
  key=chat.project_key()
  raw=chat.db.execute("SELECT CASE WHEN length(cast(value AS blob))<=? THEN value END FROM chat_options WHERE name=?",(cp.LIMIT,cp.KEY)).fetchone()
  raw=raw[0] if raw else "{}"
  if key not in cp.load(raw):return cp.MISSING
  now=cp.snapshot(chat.s.w);details={};startup.run(chat.s.w,details)
  return report(raw,key,now,details)
 except (OSError,ValueError,TypeError,UnicodeError):return BAD
