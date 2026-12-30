"""Conservative read-only Godot 4 serialized InputMap inspector."""
import re
from natural_chat import fold
from program_adapters import safe_path,read_text,clean_part
HEADER=re.compile(r"^\s*\[([A-Za-z0-9_./-]+)\]\s*(?:;.*)?$")
ACTION=re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_.-]{0,79})\s*=\s*\{\s*$")
EVENTS=re.compile(r'^\s*"events"\s*:\s*\[')
def requested(text):
 return fold(text).rstrip(" ?!.") in ("sprawdz sterowanie w projekcie godot","pokaz akcje sterowania godota","sprawdz mapowanie przyciskow w godot","pokaz input map godot")

def valid_body(body):
 # Balance whole dictionary, respecting quoted strings and escapes.
 stack=['{'];quote=False
 for line in body:
  escaped=False
  for c in line:
   if quote:
    if escaped:escaped=False;continue
    if c=="\\":escaped=True;continue
    if c=='"':quote=False
    continue
   if c=='"':quote=True;continue
   if c in "{[(":stack.append(c)
   elif c in "}])":
    if not stack or stack.pop()!={"}":"{","]":"[",")":"("}[c]:return False
  if quote:return False
 return not stack
def inspect(source):
 lines=source.splitlines();active=False;seen=False;entries=[];name=None;body=[];partial=False
 def finish():
  nonlocal name,body,partial
  if name is None:return
  # Only standard dictionary serialization; never infer empty on malformed data.
  if not body or body[-1].strip()!="}" or not valid_body(body):status="unknown"
  else:
   starts=[i for i,line in enumerate(body) if EVENTS.match(line)]
   if len(starts)!=1:status="unknown"
   else:
    i=starts[0];rest=EVENTS.sub("",body[i],count=1).strip()
    if rest in ("]", "],"):status="empty"
    elif rest.startswith("Object(InputEvent") or (not rest and i+1<len(body) and body[i+1].lstrip().startswith("Object(InputEvent")):status="bound"
    else:status="unknown"
   # Duplicate event keys, inline object/noncanonical structure held.
  if status=="unknown":partial=True
  entries.append((name,status));name=None;body=[]
 for line in lines:
  h=HEADER.fullmatch(line)
  if h:
   if active:finish();break
   active=h[1]=="input";seen|=active;continue
  if not active:continue
  if line.lstrip().startswith(";"):continue
  m=ACTION.fullmatch(line)
  if m:
   finish();name=m[1]
   if len(entries)>=100:partial=True;break
  elif name is not None:
   if line.strip():body.append(line)
  elif line.strip():partial=True
 else:
  if active:finish()
 if not seen:return None,False
 duplicates={n for n,_ in entries if sum(k==n for k,_ in entries)>1}
 if duplicates:partial=True
 entries=[(n,"unknown" if n in duplicates else k) for n,k in entries]
 return entries,partial

def run(w):
 source=read_text(safe_path(w.root,"project.godot",{".godot"}),80000).lstrip("\ufeff")
 if "-----BEGIN " in source and "PRIVATE KEY-----" in source:raise ValueError("Odczyt wstrzymany")
 entries,partial=inspect(source)
 if entries is None:return "Nie znalazłem sekcji [input] w project.godot. Wbudowane akcje Godota mogą istnieć mimo to."
 bound=sum(k=="bound" for _,k in entries);empty=sum(k=="empty" for _,k in entries);unknown=len(entries)-bound-empty
 # Each explicit dictionary only, no raw bindings or configuration values.
 answer=f"Akcje sterowania Godot: {len(entries)}; z zapisanym zdarzeniem: {bound}; puste: {empty}; niepotwierdzone: {unknown}."
 for n,k in entries[:12]:answer+=f"\n• {n if clean_part(n) else '[nazwa ukryta]'}: "+{"bound":"zapisane zdarzenie","empty":"brak zdarzeń","unknown":"niepotwierdzone"}[k]
 if partial or len(entries)>12:answer+="\nWynik ograniczony do rozpoznanej serializacji."
 return answer+"\nTo nie test urządzenia ani pełna lista akcji silnika. Projekt pozostaje bez zmian."
