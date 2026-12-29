"""Read-only, bounded actual-source evidence, never sent to the model."""
import re
from natural_chat import fold
from project_read import scrub
from agent import digest

def requested(text):
 t=fold(text).rstrip(" .!?")
 return bool(re.fullmatch(r"(?:prosze )?(?:pokaz|wyswietl|podaj) (?:mi )?(?:ostatnia poprawke|ostatnia zmiane|ostatnie zmiany|roznice w kodzie|roznice ostatniej poprawki)",t))

def summary(path,before,after,verified):
 if any("-----BEGIN " in x and "PRIVATE KEY-----" in x for x in (before,after)):
  return "Plik może zawierać prywatny klucz; nie pokazuję treści."
 a=before.splitlines();b=after.splitlines()
 start=0;tail=0
 while start<min(len(a),len(b)) and a[start]==b[start]:start+=1
 while tail<min(len(a)-start,len(b)-start) and a[-1-tail]==b[-1-tail]:tail+=1
 old=a[start:len(a)-tail];new=b[start:len(b)-tail]
 label="Zapis potwierdzony ponownym odczytem." if verified else "Propozycja czeka na zatwierdzenie."
 lines=[f"Ostatnia poprawka: {path}. {label}"]
 if not old and not new:
  lines.append("Treść wierszy jest identyczna; różnią się zakończenia lub format pliku.")
 else:
  lines.append(f"Zakres różnicy od wiersza {start+1}:")
  for title,rows,mark in [("Przed",old,"−"),("Po",new,"+")]:
   lines.append(title+":")
   if not rows:lines.append("(brak)")
   for i,x in enumerate(rows[:5],start+1):
    safe=scrub(x);lines.append(f"{mark} {i}: {safe[:180]}"+("…" if len(safe)>180 else ""))
   if len(rows)>5:lines.append(f"… dalsze {len(rows)-5} wierszy zakresu")
 lines.append("Nie uruchamiałem projektu ani nie zmieniałem pliku.")
 return "\n".join(lines)

def evidence(state):
 w=state.w
 if w.groups:raise ValueError("Ostatnia propozycja obejmuje kilka plików; zobacz jej szczegóły.")
 if len(w.pending)>1:raise ValueError("Jest więcej niż jedna propozycja; wybierz konkretną.")
 if w.pending:
  row=next(iter(w.pending.values()))
  if row.get("undo"):
   _,path,before,current=state.undo.candidate(w)
   return summary(path,current.decode(),before.decode(),False)
  path=row["path"];source=w.read(path) if w.path(path).exists() else None
  if (digest(source) if source is not None else None)!=row["old"]:raise ValueError("Plik zmienił się od przygotowania poprawki.")
  return summary(path,source or "",row["text"],False)
 _,path,before,current=state.undo.candidate(w)
 return summary(path,before.decode(),current.decode(),True)
