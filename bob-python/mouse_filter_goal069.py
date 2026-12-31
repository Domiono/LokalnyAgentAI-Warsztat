"""Existing pressed signal, but one visible button explicitly ignores pointer input."""
import re
from natural_chat import fold
from coding_goal_host068 import authority
from godot_node_repair067 import root_script
from missing_signal_goal068 import nodes,handler,property_text,sections
from godot_signal_repair066 import snake
from project_audit052 import safe_label
HOLD="Nie potwierdziłem jednego bezpiecznego ustawienia kliknięcia. Scena ma dodatkowe elementy lub niejednoznaczne właściwości. Niczego nie zmieniłem."
def request(text):
 if not isinstance(text,str) or len(text)>300 or authority(text,"diagnosis") is None:return False
 t=fold(text)
 return bool(re.search(r"\bklik\w*\b",t) and re.search(r"\b(?:nie reaguje|nie dziala|nic sie nie dzieje)\b",t) and re.search(r"\b(?:napraw\w*|popraw\w*|ogarnij|sprawdz\w*|znajdz przyczyn\w*)\b",t) and not re.search(r"\b(?:a potem|nastepnie|rownoczesnie|oraz)\b",t))
def properties(body,allowed):
 out={}
 for row in body:
  if not row or row.startswith(";"):continue
  m=re.fullmatch(r'([a-z_]+)\s*=\s*(.+)',row)
  if not m or m[1] not in allowed or m[1] in out:raise ValueError(HOLD)
  out[m[1]]=m[2]
 return out
OFFSETS={"offset_left","offset_top","offset_right","offset_bottom"}
def rect(props):
 vals=[]
 for key in ("offset_left","offset_top","offset_right","offset_bottom"):
  value=props.get(key,"0")
  if not re.fullmatch(r"\d{1,4}(?:\.\d{1,4})?",value):raise ValueError(HOLD)
  vals.append(float(value))
 a,b,c,d=vals
 if c<=a or d<=b:raise ValueError(HOLD)
 return vals
def replace_button(scene,button):
 if "\r" in scene.replace("\r\n","") or "\r\n" in scene and "\n" in scene.replace("\r\n",""):raise ValueError(HOLD)
 rows=scene.splitlines(keepends=True);current=False;count=0
 for i,row in enumerate(rows):
  s=row.strip()
  if s.startswith("["):current=bool(re.fullmatch(r'\[node name="'+re.escape(button)+r'" type="Button" parent="\."\]',s))
  elif current and re.fullmatch(r"mouse_filter\s*=\s*2",s):
   rows[i]=re.sub(r"(?<=\=)([ \t]*)2(?=[ \t]*(?:\r?\n)?$)",r"\g<1>0",row);count+=1
 if count!=1 or "".join(rows)==scene:raise ValueError(HOLD)
 return "".join(rows)
def inspect(sources,goal):
 roots=[];refs=[];observed=False;uncertain=False;hits=[]
 for path,scene in sources.items():
  if not path.endswith(".tscn"):continue
  try:
   known,typ,script,allrefs=root_script(scene);refs.extend(allrefs)
   if script and script in sources:roots.append((path,typ,script,allrefs))
   elif script:uncertain=True
  except (ValueError,TypeError,KeyError):uncertain=True
 for path,typ,script,allrefs in roots:
  scene=sources[path];h=handler(sources[script],typ)
  if h is None or typ!="Control":continue
  method,label,value,line=h
  try:local,connections=nodes(scene)
  except (ValueError,TypeError,KeyError):uncertain=True;continue
  if not connections:continue
  buttons=[p for p,(t,body) in local.items() if t=="Button" and any(re.fullmatch(r"mouse_filter\s*=\s*2",x) for x in body)]
  if not buttons:continue
  observed=True
  try:
   if len(buttons)!=1 or len(local)!=3 or allrefs!=[script] or refs.count(script)!=1:raise ValueError(HOLD)
   button=buttons[0]
   if "/" in button or "/" in label or button==label or label not in local or local[label][0]!="Label" or method!="_on_"+snake(button)+"_pressed":raise ValueError(HOLD)
   if connections!=[f'[connection signal="pressed" from="{button}" to="." method="{method}"]']:raise ValueError(HOLD)
   ss=sections(scene)
   if len(ss)!=6 or sum(x[0].startswith("[ext_resource type=\"Script\" ") for x in ss)!=1 or any(x[0].startswith("[sub_resource ") or x[0].startswith("[connection ") and any(y and not y.startswith(";") for y in x[1]) for x in ss):raise ValueError(HOLD)
   root=properties(local["."][1],OFFSETS|{"script"})
   b=properties(local[button][1],OFFSETS|{"text","mouse_filter","visible","disabled"})
   l=properties(local[label][1],OFFSETS|{"text","mouse_filter"})
   if b.get("mouse_filter")!="2" or b.get("visible","true")!="true" or b.get("disabled","false")!="false" or l.get("mouse_filter")!="2":raise ValueError(HOLD)
   rr,br,lr=rect(root),rect(b),rect(l)
   if not(rr[0]<=br[0]<br[2]<=rr[2] and rr[1]<=br[1]<br[3]<=rr[3]) or not(br[2]<=lr[0] or lr[2]<=br[0] or br[3]<=lr[1] or lr[3]<=br[1]):raise ValueError(HOLD)
   old=property_text(local[label][1])
   if old is None or old==value:raise ValueError(HOLD)
   new=replace_button(scene,button)
   check=nodes(new)[0]
   if properties(check[button][1],OFFSETS|{"text","mouse_filter","visible","disabled"}).get("mouse_filter")!="0":raise ValueError(HOLD)
   hits.append((path,script,button,label,new))
  except (ValueError,TypeError,KeyError):uncertain=True
 if not observed:return None
 if uncertain or len(hits)!=1 or re.search(r"(?m)^\s*\[autoload\]\s*$",sources.get("project.godot","")):return HOLD,None,None
 path,script,button,label,new=hits[0]
 return f"W {safe_label(path)} przycisk {safe_label(button)} ma prawidłowe połączenie pressed, ale ignoruje zdarzenia myszy (mouse_filter=2). Istniejąca metoda w {safe_label(script)} zmienia napis w {safe_label(label)}; nie znalazłem innego nakładającego się elementu tej sceny. Proponuję zmienić tylko sposób odbioru kliknięcia. Kontrola statyczna, nie test silnika.",path,new
