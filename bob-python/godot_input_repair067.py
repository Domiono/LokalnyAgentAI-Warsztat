"""Reviewed explicit keyboard mapping for actual referenced Godot Input action."""
import re
from godot_input054 import inspect,HEADER,ACTION
from godot_input_usage054 import usages
from godot_signal_repair066 import read_bytes
from project_audit052 import read_bytes as read_code
from example_memory059 import digest
STALE="Konfiguracja sterowania, skrypty lub zakres projektu zmieniły się podczas kontroli. Ponów diagnozę."
BAD="Nie potwierdziłem bezpiecznego przypisania. Wymagam jawnej akcji używanej w skrypcie, klawisza A–Z, 0–9 lub Space oraz braku istniejącego przypisania lub konfliktu. Bez zmian."
BUSY="Najpierw zatwierdź lub odrzuć oczekującą poprawkę."
NAME=r"[A-Za-z_][A-Za-z0-9_.-]{0,79}"
def request(text):
 m=re.fullmatch(r"(?iu)(?:.+?[,;–—-]\s*)?przypisz\s+(?:klawisz\s+)?(Space|[A-Z0-9])\s+do\s+akcji\s+("+NAME+r")(?:\s+w\s+Godot)?[.!?]?",text.strip())
 return (m[2],m[1].upper()) if m else None
def need(ok):
 if not ok:raise ValueError(BAD)
def inspect_edit(source,action,key):
 need(not action.startswith("ui_") and not re.search(r"secret|credential|password|token|private_key",action,re.I) and len(source.encode())<=80000)
 code=32 if key=="SPACE" else ord(key)
 entries,partial=inspect(source);need(not partial)
 rows=source.splitlines(keepends=True);nl="\r\n" if "\r\n" in source else "\n";sections=[(i,m[1]) for i,r in enumerate(rows) if (m:=HEADER.fullmatch(r.rstrip("\r\n")))]
 inputs=[i for i,n in sections if n=="input"];need(len(inputs)<=1)
 event=f'Object(InputEventKey,"physical_keycode":{code})'
 if not inputs:
  need(not entries)
  suffix=("" if source.endswith(("\n","\r")) else nl)+nl+"[input]"+nl+nl+action+"={"+nl+'"deadzone": 0.5,'+nl+'"events": ['+event+"]"+nl+"}"+nl
  changed=source+suffix
 else:
  start=inputs[0];end=next((i for i,n in sections if i>start),len(rows))
  block="".join(rows[start+1:end])
  objs=re.findall(r'Object\(InputEventKey[^)]*\)',block)
  for obj in objs:
   codes=[int(x) for x in re.findall(r'"(?:physical_keycode|keycode)"\s*:\s*([0-9]+)',obj)]
   need(codes and code not in codes)
  need(block.count("Object(InputEventKey")==len(objs))
  states=dict(entries or [])
  if action not in states:
   entry=action+"={"+nl+'"deadzone": 0.5,'+nl+'"events": ['+event+"]"+nl+"}"+nl+nl
   if end==len(rows) and rows and not rows[-1].endswith(("\n","\r")):entry=nl+entry
   rows.insert(end,entry);changed="".join(rows)
  else:
   need(states[action]=="empty")
   hits=[i for i in range(start+1,end) if (m:=ACTION.fullmatch(rows[i].rstrip("\r\n"))) and m[1]==action];need(len(hits)==1)
   stop=next((i for i in range(hits[0]+1,end) if ACTION.fullmatch(rows[i].rstrip("\r\n"))),end)
   opts=[i for i in range(hits[0]+1,stop) if re.fullmatch(r'\s*"events"\s*:\s*\[\s*\]\s*,?\s*',rows[i])]
   need(len(opts)==1);i=opts[0];rows[i]=re.sub(r'\[\s*\]',lambda m:"["+event+"]",rows[i],count=1);changed="".join(rows)
 new,partial=inspect(changed);need(not partial and dict(new).get(action)=="bound" and all(dict(new).get(n)==s for n,s in (entries or []) if n!=action))
 return changed,code
def scan(chat,text):
 action,key=request(text) or (None,None);need(action is not None)
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory();files=[p for p in inv["files"] if p.endswith(".gd")];need(not inv["truncated"] and 0<len(files)<=48)
 raw=read_bytes(w,"project.godot");source=raw.decode("utf8");marks={};hits=[];total=len(raw)
 for path in files:
  b=read_code(w,path);total+=len(b);need(total<2_000_000);body=b.decode("utf8")
  need(not re.search(r'\bInputMap\s*\.\s*(?:add_action|erase_action|action_add_event|action_erase_event|action_erase_events|action_set_deadzone|load_from_project_settings)\s*\(',body))
  found,partial=usages(body);need(not partial)
  hits.extend((path,line) for line,name in found if name==action);marks[path]=digest(body)
 need(hits)
 new,code=inspect_edit(source,action,key)
 need(project==chat.project_key() and inv==w.list_inventory() and raw==read_bytes(w,"project.godot") and all(digest(read_code(w,p).decode("utf8"))==h for p,h in marks.items()))
 msg=f"Akcja {action} występuje w skryptach ({len(hits)} wywołań). Przygotowałem przypisanie fizycznego klawisza {key} w project.godot, bez zmiany innych akcji. Kontrola statyczna, nie test urządzenia. Zatwierdź zapis."
 return msg,new,{"project":project,"task":text,"inventory":digest(str(inv)),"scripts":marks,"path":"project.godot","new":digest(new),"source":digest(source)}
def handle(chat,text):
 w=chat.s.w
 if w.pending or w.groups:return BUSY
 k=None
 try:
  answer,new,marker=scan(chat,text);old=read_bytes(w,"project.godot").decode("utf8")
  k=w.propose_input_godot(new,marker,old)["proposal"]
  if scan(chat,text)!=(answer,new,marker):raise RuntimeError(STALE)
  return answer
 except (ValueError,OSError,KeyError,TypeError,UnicodeError,RuntimeError):
  if k:w.pending.pop(k,None)
  return BAD
def verify(chat,row):
 m=row.get("input_repair067")
 if m is None:return
 try:r=scan(chat,m["task"])
 except Exception as e:raise ValueError(STALE) from e
 if row["path"]!="project.godot" or r[1]!=row.get("text") or r[2]!=m:raise ValueError(STALE)
