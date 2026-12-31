"""Static scene-bound AnimationPlayer name repair. No project execution."""
import re,hashlib
import diagnosis
from natural_chat import fold
from coding_goal_host068 import authority
from godot_node_repair067 import root_script,STALE
from godot_connections060 import attrs
from godot_signal_repair066 import listing_for,read_bytes,distance,BASE
from godot_nodes057 import PATH
from project_audit052 import safe_label
from example_memory059 import digest
import negative_lesson065 as negative
HOLD="Nie potwierdziłem jednej lokalnej nazwy animacji w rzeczywiście przypisanej bibliotece. Niczego nie zmieniłem."
ID=r"[A-Za-z0-9_][A-Za-z0-9_-]{0,63}"
CLIP=r"[A-Za-z][A-Za-z0-9_]{3,63}"
HEADER=re.compile(r"\[(?:gd_scene|ext_resource|sub_resource|node|connection)(?: [^\]\r\n]+)?\]")
CALL=re.compile(r'[ \t]+(?:\$([A-Za-z0-9_]+(?:/[A-Za-z0-9_]+)*)|get_node\("('+PATH+r')"\))\.play\("('+CLIP+r')"\)')
MOTION=((r"\bchod\w*\b",r"walk|gait|chod"),(r"\bbieg\w*\b",r"run|sprint|bieg"),(r"\bskok\w*\b|\bskacz\w*\b",r"jump|skok"))
def request(text):
 if not isinstance(text,str) or len(text)>300:return False
 t=fold(text)
 return authority(text,"diagnosis") is not None and bool(re.search(r"\banimac\w*\b",t) and (diagnosis.symptom(text) or re.search(r"\bnie odtwarza\w*\b",t)) and re.search(r"\b(?:napraw\w*|popraw\w*|ogarnij|zaradz\w*|sprawdz\w*|znajdz przyczyn\w*)\b",t))
def related(goal,name):
 t=fold(goal);n=fold(name)
 return all(not re.search(q,t) or re.search(k,n) for q,k in MOTION)
def sections(scene):
 out=[];head=None;body=[]
 for raw in scene.splitlines():
  s=raw.strip()
  if HEADER.fullmatch(s):
   if head is not None:out.append((head,body))
   head=s;body=[]
  elif head is None:
   if s:raise ValueError(HOLD)
  else:body.append(s)
 if head is not None:out.append((head,body))
 return out
def mapping(body,prop,key_pattern):
 # Read one literal dictionary assignment, no escaped keys, duplicate keys,
 # ext resources, additional calls or computed values.
 matches=[i for i,s in enumerate(body) if re.match(re.escape(prop)+r"\s*=",s)]
 if len(matches)!=1:raise ValueError(HOLD)
 i=matches[0];lines=[body[i]]
 if not body[i].endswith("}"):
  for s in body[i+1:]:
   lines.append(s)
   if s.endswith("}"):break
 block=" ".join(lines)
 m=re.fullmatch(re.escape(prop)+r'\s*=\s*\{\s*(.*?)\s*\}',block)
 if not m:raise ValueError(HOLD)
 pairs={}
 for item in m[1].split(","):
  r=re.fullmatch(r'\s*&?"('+key_pattern+r')"\s*:\s*SubResource\("('+ID+r')"\)\s*',item)
  if not r or r[1] in pairs or len(pairs)>=8:raise ValueError(HOLD)
  pairs[r[1]]=r[2]
 return pairs
def clip_names(scene,path):
 from godot_tracks057 import clean
 clean(scene)
 sub={};nodes={}
 for header,body in sections(scene):
  if header.startswith("[sub_resource "):
   a=attrs(header)
   if set(a)!={"type","id"} or a["id"] in sub:raise ValueError(HOLD)
   sub[a["id"]]=(a["type"],body)
  elif header.startswith("[node "):
   a=attrs(header);parent=a.get("parent")
   p="." if parent is None else a["name"] if parent=="." else parent+"/"+a["name"]
   if p in nodes:raise ValueError(HOLD)
   nodes[p]=(a.get("type"),body)
 if path not in nodes or nodes[path][0]!="AnimationPlayer":raise ValueError(HOLD)
 body=nodes[path][1]
 if any(re.match(r"^script\s*=",s) for s in body):raise ValueError(HOLD)
 lib=mapping(body,"libraries",r"")
 if set(lib)!={""} or sub.get(lib[""],("",[]))[0]!="AnimationLibrary":raise ValueError(HOLD)
 clips=mapping(sub[lib[""]][1],"_data",CLIP)
 if any(sub.get(v,("",[]))[0]!="Animation" for v in clips.values()):raise ValueError(HOLD)
 return set(clips)
def call(source,typ):
 rows=[(i,x.rstrip()) for i,x in enumerate(source.splitlines(),1) if x.strip() and not x.lstrip().startswith("#")]
 if typ not in BASE or len(rows)!=3 or rows[0][1]!="extends "+typ or not re.fullmatch(r"func [A-Za-z_]\w*\(\):",rows[1][1]):return None
 m=CALL.fullmatch(rows[2][1])
 if not m:return None
 return m[1] or m[2],m[3],rows[2][0]
def inspect(sources,goal):
 roots=[];refs=[];uncertain=False
 for scene,s in sources.items():
  if not scene.endswith(".tscn"):continue
  try:
   known,typ,script,allrefs=root_script(s);refs.extend(allrefs)
   if script and allrefs!=[script]:uncertain=True
   if script and script in sources:roots.append((scene,typ,script))
   elif script:uncertain=True
  except (ValueError,TypeError,KeyError):uncertain=True
 hits=[];observed=False
 for scene,typ,script in roots:
  c=call(sources[script],typ)
  if c is None:continue
  path,old,line=c
  try:names=clip_names(sources[scene],path)
  except (ValueError,TypeError,KeyError):uncertain=True;observed=True;continue
  if old in names:continue
  observed=True
  candidates=[n for n in names if 1<=distance(old,n)<=2 and related(goal,n)]
  if refs.count(script)!=1 or len(candidates)!=1:uncertain=True;continue
  # Even if the goal mentions a specific motion, another close name is ambiguous.
  if len([n for n in names if 1<=distance(old,n)<=2])!=1:uncertain=True;continue
  new=candidates[0];rows=sources[script].splitlines(keepends=True)
  token='"'+old+'"'
  if rows[line-1].count(token)!=1:uncertain=True;continue
  rows[line-1]=rows[line-1].replace(token,'"'+new+'"',1);candidate="".join(rows)
  if call(candidate,typ)!=(path,new,line):uncertain=True;continue
  hits.append((scene,script,path,old,new,line,candidate))
 if not observed:return None
 if re.search(r"(?m)^\s*\[autoload\]\s*$",sources.get("project.godot","")):uncertain=True
 if uncertain or len(hits)!=1:return HOLD,None,None
 scene,script,path,old,new,line,candidate=hits[0]
 answer=f"{safe_label(script)}:{line} próbuje odtworzyć {old}, ale w {safe_label(scene)} węzeł {safe_label(path)} ma w przypisanej bibliotece jedną podobną animację {new}. Potwierdziłem nazwę w rzeczywistych deklaracjach sceny. Zmiana dotyczy jednego literału; klipy pozostają bez zmian. Kontrola statyczna, nie test silnika."
 return answer,script,candidate
def scan(chat,text):
 w=chat.s.w
 try:listing=listing_for(w)
 except (OSError,ValueError):return None
 project=chat.project_key();paths,limited=listing
 if limited or len(paths)>48:return None
 sources={};marks={};size=0
 for p in paths:
  b=read_bytes(w,p);size+=len(b)
  if size>2_000_000:return None
  sources[p]=b.decode("utf8");marks[p]=hashlib.sha256(b).hexdigest()
 r=inspect(sources,text)
 if r is None:return None
 if project!=chat.project_key() or listing!=listing_for(w) or any(hashlib.sha256(read_bytes(w,p)).hexdigest()!=h for p,h in marks.items()):raise RuntimeError(STALE)
 answer,p,new=r
 return answer,p,new,{"kind":"animation_name068","project":project,"task":text,"files":marks,"inventory":digest(str(listing)),"path":p,"new":digest(new)} if new is not None else None
def handle(chat,text):
 if not request(text) or chat.s.w.pending or chat.s.w.groups:return None
 w=chat.s.w;allow=authority(text,"diagnosis");k=None;observed=False
 try:
  r=scan(chat,text)
  if r is None:return None
  observed=True;answer,p,new,mark=r
  if new is None:return answer
  if not allow:return answer+" Tylko sprawdziłem; nie zapisałem pliku."
  old=read_bytes(w,p).decode("utf8")
  if negative.blocked(chat,mark["project"],p,old,new):return negative.BLOCK
  if scan(chat,text)!=r:raise RuntimeError(STALE)
  k=w.propose(p,new,expected=digest(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
  if scan(chat,text)!=r:raise RuntimeError(STALE)
  if negative.blocked(chat,mark["project"],p,old,new):w.pending.pop(k,None);return negative.BLOCK
  w.pending[k].update(exact_old=digest(old),node_repair067=mark)
  return answer+" Zatwierdź jedną zmianę."
 except negative.Unavailable:
  if k:w.pending.pop(k,None)
  return negative.UNAVAILABLE
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (OSError,ValueError,KeyError,TypeError,UnicodeError,RecursionError):
  if k:w.pending.pop(k,None)
  return HOLD if observed else None
