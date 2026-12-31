"""Insert only explicitly declared primitive defaults for missing required config keys."""
import json,re,hashlib,math
from natural_chat import fold
from json_format052 import validate
from json_schema056 import report,kind
from project_audit052 import read_bytes,safe_label
from project_read import scrub
from example_memory059 import digest
BAD="Nie potwierdziłem jednej bezpiecznej poprawki konfiguracji. Wymagam lokalnego schematu, poprawnych istniejących pól i jawnych wartości domyślnych wszystkich braków. Niczego nie zmieniłem."
STALE="Konfiguracja, schemat lub zakres projektu zmieniły się podczas kontroli. Ponów polecenie."
BUSY="Najpierw zatwierdź lub odrzuć oczekującą poprawkę."
NAME=r"[A-Za-z0-9_./-]{1,160}\.json"
def request(text):
 t=fold(text)
 m=re.fullmatch(r"(?iu)(?:napraw|uzupełnij|uzupelnij|popraw)\s+(?:json|konfigurację|konfiguracje)\s+("+NAME+r")\s+(?:według|wedlug)\s+schematu\s+("+NAME+r")[?!]?",text.strip())
 if m:return m.groups()
 if re.search(r"\b(napraw|uzupelnij|popraw)\b",t) and re.search(r"\b(konfigurac\w*|json)\b",t) and re.search(r"\b(wedlug|zgodnie ze) schemat\w*\b",t):return ()
 return None
def check_source(s):
 validate(s)
 if scrub(s)!=s:raise ValueError(BAD)
 return json.loads(s)
def prepare(config,schema):
 doc=check_source(config);spec=check_source(schema)
 if not isinstance(doc,dict) or not isinstance(spec,dict):raise ValueError(BAD)
 props=spec.get("properties",{});req=spec.get("required",[])
 if not isinstance(props,dict) or not isinstance(req,list):raise ValueError(BAD)
 plain={**spec,"properties":{}}
 for k,rule in props.items():
  if not isinstance(rule,dict) or set(rule)-{"type","default"} or "type" not in rule:raise ValueError(BAD)
  plain["properties"][k]={"type":rule["type"]}
 schema_plain=json.dumps(plain,ensure_ascii=True,allow_nan=False)
 # Reuse the validated, conservative schema subset; unsupported keywords fail.
 before=report(config,schema_plain)
 missing=[k for k in req if k not in doc]
 if not missing:
  if "brak wymaganych pól 0, błędne typy 0, niedozwolone dodatkowe pola 0." not in before:raise ValueError(BAD)
  return None
 if len(missing)>8 or f"brak wymaganych pól {len(missing)}, błędne typy 0, niedozwolone dodatkowe pola 0." not in before:raise ValueError(BAD)
 defaults={}
 for k in missing:
  if not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}",k) or scrub(k+": x")!=k+": x":raise ValueError(BAD)
  rule=props.get(k)
  if not rule or "default" not in rule:raise ValueError(BAD)
  v=rule["default"]
  if type(v) not in (str,int,float,bool,type(None)) or kind(v)!=rule["type"] or type(v) is str and (len(v)>256 or any(ord(c)<32 for c in v)) or type(v) in (int,float) and (not math.isfinite(v) or abs(v)>1e12):raise ValueError(BAD)
  defaults[k]=v
 # Preserve every existing byte; insert only before whitespace preceding root's closing brace.
 end=len(config.rstrip())-1
 if end<0 or config[end]!="}":raise ValueError(BAD)
 at=len(config[:end].rstrip());prefix=config[:at];suffix=config[at:]
 nl="\r\n" if "\r\n" in config else "\n";multi="\n" in config
 if multi:
  m=re.search(r'(?m)^([ \t]+)"',config);indent=m[1] if m else "  "
  sep=","+nl+indent;first=("," if doc else "")+nl+indent
 else:sep=", ";first=", " if doc else ""
 insertion=first+sep.join(json.dumps(k,ensure_ascii=True)+": "+json.dumps(v,ensure_ascii=True,allow_nan=False) for k,v in defaults.items())
 candidate=prefix+insertion+suffix
 if check_source(candidate)!={**doc,**defaults}:raise ValueError(BAD)
 after=report(candidate,schema_plain)
 if "brak wymaganych pól 0, błędne typy 0, niedozwolone dodatkowe pola 0." not in after:raise ValueError(BAD)
 return candidate,tuple(missing)
def scan(chat,text):
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory();paths=set(inv["files"])
 if inv["truncated"]:return BAD,None,None,None
 req=request(text)
 if req is None:raise ValueError(BAD)
 pairs=[req] if req else [(p[:-12]+".json",p) for p in sorted(paths) if p.endswith(".schema.json") and p[:-12]+".json" in paths]
 # ".schema.json" is 12 characters
 if not pairs or len(pairs)>24:return BAD,None,None,None
 marks={};results=[];size=0
 for p,s in pairs:
  if p==s or p.endswith(".schema.json") or p not in paths or s not in paths:raise ValueError(BAD)
  raw_a=read_bytes(w,p);raw_b=read_bytes(w,s);size+=len(raw_a)+len(raw_b)
  if size>2_000_000:raise ValueError(BAD)
  marks[p]=hashlib.sha256(raw_a).hexdigest();marks[s]=hashlib.sha256(raw_b).hexdigest()
  r=prepare(raw_a.decode("utf-8"),raw_b.decode("utf-8"))
  if r is not None:results.append((p,s,r))
 if project!=chat.project_key() or inv!=w.list_inventory() or any(hashlib.sha256(read_bytes(w,p)).hexdigest()!=h for p,h in marks.items()):raise RuntimeError(STALE)
 if len(results)!=1:return BAD,None,None,None
 p,s,(new,keys)=results[0]
 answer=f"Konfiguracja {safe_label(p)}: brakuje {len(keys)} wymaganych pól ({', '.join(keys)}). Schemat {safe_label(s)} podaje dla nich jawne wartości domyślne. Przygotowałem wyłącznie dodanie tych pól, zachowując istniejące bajty; kontrola schematu po zmianie: 0 braków, 0 błędnych typów, 0 niedozwolonych dodatkowych pól. Zatwierdź zapis. Nie uruchomiłem projektu."
 return answer,p,new,{"project":project,"task":text,"inventory":digest(str(inv)),"files":marks,"path":p,"new":digest(new)}
def handle(chat,text):
 w=chat.s.w
 if w.pending or w.groups:return BUSY
 k=None
 try:
  found=scan(chat,text);answer,p,new,marker=found
  if new is None:return answer
  old=read_bytes(w,p).decode("utf-8");k=w.propose(p,new,expected=digest(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
  if scan(chat,text)!=found:raise RuntimeError(STALE)
  w.pending[k].update(exact_old=digest(old),schema_defaults067=marker)
  return answer
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (ValueError,OSError,TypeError,KeyError,UnicodeError,RecursionError,OverflowError):
  if k:w.pending.pop(k,None)
  return BAD
def verify(chat,row):
 m=row.get("schema_defaults067")
 if m is None:return
 try:
  if m.get("kind")=="config_key068":
   import config_key_goal068
   r=config_key_goal068.scan(chat,m["task"],True)
  else:r=scan(chat,m["task"])
 except Exception as e:raise ValueError(STALE) from e
 if r is None or r[3]!=m or r[1]!=row.get("path") or r[2]!=row.get("text"):raise ValueError(STALE)
