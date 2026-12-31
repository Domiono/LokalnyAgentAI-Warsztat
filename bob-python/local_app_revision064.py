"""Natural iterative editing of Bob-generated programs; verified new copy only."""
import re
import calculator_app064 as calc,form_app064 as form,local_app_preview064 as prior
HOLD="Nie potwierdziłem poprzedniego programu lub konkretnej zmiany. Najpierw utwórz kalkulator albo formularz w rozmowie. Nie nadpisuję plików."
NAME=r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.html"
PAT=re.compile(r"(?iu)(?:dodaj (?:do formularza )?pole\s+|zmień wzór na\s+|zmien wzor na\s+)(.{2,220}?)(?:[.;]\s*zapisz\s+(?:go\s+)?jako\s+("+NAME+r"))?[?!]?")
def request(t):
 m=PAT.fullmatch(t.strip())
 if not m:return None
 mode="form" if t.lower().startswith("dodaj") else "calculator"
 return mode,m[1].strip(),m[2]
def plan(chat,a,cmd):
 raw=prior.verified(chat,a)
 mode,change,name=cmd
 if a["app"]!=mode:raise ValueError(HOLD)
 old=a["name"]
 if name is None:
  stem=old[:-5];m=re.fullmatch(r"(.+)-v([1-9][0-9]{0,2})",stem)
  name=(m[1]+f"-v{int(m[2])+1}" if m else stem+"-v2")+".html"
 if not re.fullmatch(NAME,name,re.I) or name.casefold()==old.casefold():raise FileExistsError(name)
 if mode=="form":
  if len(form.parse(change))!=1:raise ValueError(HOLD)
  body=a["body"]+", "+change
  data,fields=form.build(body);labels=[f["label"] for f in fields]
 else:
  body=change;data,labels=calc.build(body)
 if len(body)>220 or raw==data:raise ValueError(HOLD)
 return name,body,data,labels,raw
def handle(chat,a,cmd):
 created=False;name=""
 try:
  name,body,data,labels,raw=plan(chat,a,cmd)
  if prior.verified(chat,a)!=raw:raise ValueError(HOLD)
  calc.save(chat.s.w.root,name,data);created=True
  if prior.verified(chat,a)!=raw:raise ValueError(HOLD)
  return chat.result(f"Utworzyłem poprawioną kopię programu {name}. Pola: "+", ".join(labels)+f". Oryginał {a['name']} pozostał identyczny. Zapis sprawdzony bajtowo.",anchor=prior.anchor(chat,cmd[0],name,body,data))
 except FileExistsError:return chat.result("Nie nadpisałem istniejącego pliku. Podaj nową nazwę HTML.",anchor=a)
 except RuntimeError as exc:return chat.result(str(exc) if str(exc).startswith("Nie potwierdziłem zapisu") else HOLD)
 except (ValueError,OSError,TypeError,KeyError):return chat.result("Kopia mogła zostać utworzona; nie potwierdziłem stanu oryginału. Sprawdź oba pliki." if created else HOLD)
