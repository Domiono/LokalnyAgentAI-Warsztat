"""Cross-check literal Input calls against explicitly serialized project actions."""
import re
from natural_chat import fold
from program_adapters import safe_path,read_text,clean_part
from project_audit052 import read_bytes,safe_label,LIMIT,MAX_BYTES
from godot_input054 import inspect
CALL=re.compile(r'''(?<![A-Za-z0-9_.])Input\s*\.\s*(?:is_action_pressed|is_action_just_pressed|is_action_just_released|get_action_strength|get_action_raw_strength)\s*\(\s*&?("|')([A-Za-z_][A-Za-z0-9_.-]{0,79})\1\s*[,)]''')
def requested(text):
 return fold(text).rstrip(" ?!.") in ("sprawdz brakujace akcje sterowania godot","sprawdz akcje input w skryptach godot","porownaj akcje sterowania ze skryptami godot")
def usages(body):
 found=[];state=""
 for n,line in enumerate(body.splitlines(),1):
  if n>5000:return found,True
  i=0
  while i<len(line):
   c=line[i]
   if state:
    if c=="\\":i+=2;continue
    if line.startswith(state,i):i+=len(state);state="";continue
    i+=1;continue
   if c=="#":break
   m=CALL.match(line,i)
   if m:
    found.append((n,m[2]));i=m.end();continue
   if c in ("'",'"'):
    state=c*3 if line.startswith(c*3,i) else c
    i+=len(state);continue
   i+=1
  if len(state)==1:
   if not line.endswith("\\"):return found,True
 return found,bool(state)
def run(w):
 config=read_text(safe_path(w.root,"project.godot",{".godot"}),80000).lstrip("\ufeff")
 if "-----BEGIN " in config and "PRIVATE KEY-----" in config:raise ValueError("Odczyt wstrzymany")
 mappings,partial=inspect(config)
 declared={n for n,_ in (mappings or [])}
 inv=w.list_inventory();files=[p for p in inv["files"] if p.lower().endswith(".gd")]
 partial|=inv["truncated"] or len(files)>LIMIT
 found=missing=builtin=scanned=failed=total=0;rows=[]
 for path in files[:LIMIT]:
  try:
   raw=read_bytes(w,path)
   if total+len(raw)>MAX_BYTES:partial=True;break
   total+=len(raw);body=raw.decode("utf-8-sig");scanned+=1
   if "-----BEGIN " in body and "PRIVATE KEY-----" in body:partial=True;continue
   hits,incomplete=usages(body);partial|=incomplete
   for n,action in hits:
    found+=1
    if action in declared:continue
    if action.startswith("ui_"):builtin+=1;continue
    missing+=1
    if len(rows)<15:rows.append(f"• {safe_label(path)}:{n} — "+(action if clean_part(action) else "[nazwa ukryta]"))
  except (OSError,ValueError,UnicodeError):failed+=1
 b=f"Jawne wywołania Input w GDScript: {found}; bez rozpoznanej deklaracji w project.godot: {missing}; akcje ui_ pominięte: {builtin}. Sprawdzono {scanned} skryptów; niedostępne: {failed}."
 if rows:b+="\n"+"\n".join(rows)
 if partial or failed or missing>15:b+="\nWynik ograniczony; część deklaracji lub wywołań mogła pozostać niewykryta."
 return b+"\nTo kandydaci do sprawdzenia, nie potwierdzone błędy: akcje mogą być dodane dynamicznie. Nie uruchomiłem kodu ani nie zmieniłem projektu."
