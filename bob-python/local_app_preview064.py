"""Rebuild allowlisted generated program, verify exact local bytes, preview without project access."""
import hashlib,re
from program_adapters import safe_path
from natural_chat import fold
HOLD="Nie potwierdziłem programu do podglądu. Utwórz kalkulator lub formularz w rozmowie; nie uruchamiam obcego ani zmienionego HTML."
def request(t):
 return " ".join(fold(t).split()).rstrip(" .!?") in ("pokaz jak dziala","pokaz ten program","pokaz podglad programu","otworz podglad programu","uruchom ten program")
def anchor(chat,kind,name,body,raw):
 return {"kind":"local_app064","app":kind,"name":name,"body":body,"sha":hashlib.sha256(raw).hexdigest(),"project":chat.project_key()}
def verified(chat,a):
 if not isinstance(a,dict) or a.get("kind")!="local_app064" or a.get("project")!=chat.project_key():raise ValueError(HOLD)
 name,body,kind=a.get("name"),a.get("body"),a.get("app")
 if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.html",name,re.I) or not isinstance(body,str) or not 1<=len(body)<=220:raise ValueError(HOLD)
 if kind=="calculator":
  from calculator_app064 import build
 elif kind=="form":
  from form_app064 import build
 else:raise ValueError(HOLD)
 try:
  raw,_=build(body);p=safe_path(chat.s.w.root,name,{".html"})
  if p.stat().st_size!=len(raw) or hashlib.sha256(raw).hexdigest()!=a.get("sha"):raise ValueError(HOLD)
  with p.open("rb") as f:actual=f.read(len(raw)+1)
  if actual!=raw:raise ValueError(HOLD)
  return raw
 except (ValueError,OSError,TypeError):raise ValueError(HOLD)
def handle(chat,a):
 try:
  verified(chat,a)
  return chat.result("Otwieram odizolowany podgląd sprawdzonego programu. Dane testowe nie są zapisywane. Eksport CSV wykonaj w zwykłej przeglądarce.",anchor={**a,"preview":True})
 except ValueError:return chat.result(HOLD)
