"""One absent UI signal: actual root handler convention and visible Label effect.
Never instantiate the user's scene or execute its code."""
import re
import diagnosis
from natural_chat import fold
from coding_goal_host068 import authority
from godot_node_repair067 import root_script
from godot_tracks057 import clean
from godot_connections060 import attrs
from godot_nodes057 import PATH
from godot_signal_repair066 import snake,BASE
from project_audit052 import safe_label
HOLD="Nie potwierdziłem jednego brakującego połączenia przycisku z istniejącą metodą. Niczego nie zmieniłem."
BUTTONS={"Button","TextureButton"}
LABELS={"Label","RichTextLabel"}
HEADER=re.compile(r"\[(?:gd_scene|ext_resource|sub_resource|node|connection)(?: [^\]\r\n]+)?\]")
LITERAL=r'[^"\\\r\n\x00-\x1f]{1,120}'
ASSIGN=re.compile(r'[ \t]+(?:\$([A-Za-z0-9_]+(?:/[A-Za-z0-9_]+)*)|get_node\("('+PATH+r')"\))\.text\s*=\s*"('+LITERAL+r')"')
def request(text):
 if not isinstance(text,str) or len(text)>300 or authority(text,"diagnosis") is None:return False
 t=fold(text)
 return bool(re.search(r"\b(?:przycisk\w*|klik\w*)\b",t) and diagnosis.symptom(text) and re.search(r"\b(?:napraw\w*|popraw\w*|ogarnij|zaradz\w*|sprawdz\w*|znajdz przyczyn\w*)\b",t))
def sections(scene):
 out=[];head=None;body=[]
 for raw in clean(scene):
  s=raw.strip()
  if HEADER.fullmatch(s):
   if head is not None:out.append((head,body))
   head=s;body=[]
  elif head is None:
   if s:raise ValueError(HOLD)
  else:body.append(s)
 if head is not None:out.append((head,body))
 return out
def nodes(scene):
 out={};connections=[]
 for header,body in sections(scene):
  if header.startswith("[connection "):connections.append(header)
  if not header.startswith("[node "):continue
  a=attrs(header);parent=a.get("parent")
  p="." if parent is None else a["name"] if parent=="." else parent+"/"+a["name"]
  if p in out:raise ValueError(HOLD)
  out[p]=(a.get("type"),body)
 return out,connections
def handler(source,typ):
 rows=[(i,x.rstrip()) for i,x in enumerate(source.splitlines(),1) if x.strip() and not x.lstrip().startswith("#")]
 if typ not in BASE or len(rows)!=3 or rows[0][1]!="extends "+typ:return None
 f=re.fullmatch(r"func (_on_[A-Za-z0-9_]+_pressed)\(\):",rows[1][1]);a=ASSIGN.fullmatch(rows[2][1])
 if not f or not a:return None
 return f[1],a[1] or a[2],a[3],rows[1][0]
def property_text(body):
 matches=[s for s in body if re.match(r"^text\s*=",s)]
 if len(matches)!=1:return None
 m=re.fullmatch(r'text\s*=\s*"([^"\\\r\n\x00-\x1f]{0,120})"',matches[0])
 return m[1] if m else None
def append_connection(scene,button,method):
 # Preserve all original bytes, including CRLF/blank lines; append one exact declaration.
 if "\r" in scene.replace("\r\n",""):raise ValueError(HOLD)
 nl="\r\n" if "\r\n" in scene else "\n"
 if nl=="\r\n" and "\n" in scene.replace("\r\n",""):raise ValueError(HOLD)
 return scene+("" if scene.endswith(nl) else nl)+nl+f'[connection signal="pressed" from="{button}" to="." method="{method}"]'+nl
def inspect(sources,goal):
 roots=[];refs=[];uncertain=False;observed=False;hits=[]
 for scene,body in sources.items():
  if not scene.endswith(".tscn"):continue
  try:
   known,typ,script,allrefs=root_script(body);refs.extend(allrefs)
   if script and script in sources:roots.append((scene,typ,script,allrefs))
   elif script:uncertain=True
  except (ValueError,TypeError,KeyError):uncertain=True
 for scene,typ,script,allrefs in roots:
  h=handler(sources[script],typ)
  if h is None:continue
  method,label,value,line=h
  try:local,connections=nodes(sources[scene])
  except (ValueError,TypeError,KeyError):uncertain=True;observed=True;continue
  # The existing signal repair exclusively owns already declared connections.
  if connections:continue
  observed=True
  buttons=[p for p,(t,_) in local.items() if t in BUTTONS and p!="."]
  if len(buttons)!=1 or allrefs!=[script] or refs.count(script)!=1:uncertain=True;continue
  button=buttons[0]
  if method!="_on_"+snake(button.rsplit("/",1)[-1])+"_pressed" or label not in local or local[label][0] not in LABELS:uncertain=True;continue
  if any(re.fullmatch(r"(?:disabled\s*=\s*true|visible\s*=\s*false|mouse_filter\s*=\s*2)",s) for s in local[button][1]):uncertain=True;continue
  old=property_text(local[label][1])
  if old is None or old==value:uncertain=True;continue
  try:candidate=append_connection(sources[scene],button,method)
  except ValueError:uncertain=True;continue
  if nodes(candidate)[1]!=[f'[connection signal="pressed" from="{button}" to="." method="{method}"]']:uncertain=True;continue
  hits.append((scene,script,button,method,label,line,candidate))
 if not observed:return None
 if re.search(r"(?m)^\s*\[autoload\]\s*$",sources.get("project.godot","")):uncertain=True
 if uncertain or len(hits)!=1:return HOLD,None,None
 scene,script,button,method,label,line,new=hits[0]
 return f"W {safe_label(scene)} przycisk {safe_label(button)} nie ma połączenia sygnału pressed. Istnieje dokładnie dopasowana metoda {method} w {safe_label(script)}:{line}, która zmienia napis w rzeczywistym węźle {safe_label(label)}. Proponuję dopisać jedno połączenie do tej metody. Nie zmieniam skryptu ani pozostałych elementów sceny. Kontrola statyczna, nie test silnika.",scene,new
