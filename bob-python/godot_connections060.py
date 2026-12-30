"""Conservative static Godot scene signal-connection audit; no script execution."""
import re
from program_adapters import safe_path
from godot_nodes057 import PATH,scene_nodes
NAME=r"[A-Za-z_][A-Za-z0-9_]*"
ATTR=re.compile(r'([A-Za-z_][A-Za-z0-9_]*)="([^"\\\r\n]*)"')
NODE=re.compile(r'\[node(?: [A-Za-z_][A-Za-z0-9_]*="[^"\\\r\n]*")+\]')
CONNECTION=re.compile(r'\[connection(?: (?:[A-Za-z_][A-Za-z0-9_]*="[^"\\\r\n]*"|flags=\d+))+\]')
METHOD=re.compile(r'^(?:static\s+)?func\s+('+NAME+r')\s*\(')
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|zweryfikuj)\s+(?:połączenia|polaczenia)\s+(?:sygnałów|sygnalow)\s+(?:w\s+)?(?:scenie|sceny)\s+([A-Za-z0-9_./-]{1,160}\.tscn)[?!]?',text.strip())
 return m[1] if m else None

def attrs(s):
 pairs=ATTR.findall(s);d=dict(pairs)
 if len(pairs)!=len(d):raise ValueError("duplicate")
 return d
def methods(text):
 if len(text.splitlines())>5000 or '"""' in text or "'''" in text:return None
 return {m[1] for l in text.splitlines() if (m:=METHOD.match(l))}
def report(scene,read):
 known,partial=scene_nodes(scene);known.add(".");refs={};attached={};invalid=set();script_cache={}
 current=None;root=False;connections=[];held=0
 for i,l in enumerate(scene.splitlines()[1:],2):
  s=l.strip()
  if s.startswith("["):
   current=None
   if s.startswith("[ext_resource "):
    a=attrs(s)
    if a.get("type")=="Script" and "id" in a and "path" in a:
     if a["id"] in refs:raise ValueError("duplicate id")
     refs[a["id"]]=a["path"]
   elif s.startswith("[node "):
    if not NODE.fullmatch(s):continue
    a=attrs(s);name=a.get("name");parent=a.get("parent")
    if parent is None:
     if not root:current=".";root=True
    elif name and "type" in a:
     path=name if parent=="." else parent+"/"+name
     if path in known:current=path
   elif s.startswith("[connection "):
    if not CONNECTION.fullmatch(s):held+=1;continue
    a=attrs(s)
    if set(a)!={"signal","from","to","method"} or not re.fullmatch(NAME,a["signal"]) or not re.fullmatch(NAME,a["method"]) or not all(p=="." or re.fullmatch(PATH,p) for p in (a["from"],a["to"])):
     held+=1;continue
    connections.append((i,a["signal"],a["from"],a["to"],a["method"]))
  elif current is not None and re.match(r'^script\s*=',s):
   m=re.fullmatch(r'script\s*=\s*ExtResource\("([^"\\]+)"\)',s)
   if not m or current in attached:invalid.add(current)
   else:attached[current]=m[1]
 verified=missing=unknown=duplicates=0;rows=[];seen=set()
 def line(s):
  if len(rows)<12:rows.append(s)
 for n,signal,src,target,method in connections:
  key=(src,signal,target,method)
  if key in seen:duplicates+=1;line(f"• wiersz {n}: powtórzone połączenie {src}.{signal} → {'korzeń' if target=='.' else target}.{method}")
  seen.add(key)
  if src not in known or target not in known:
   if partial:unknown+=1;line(f"• wiersz {n}: węzeł niepotwierdzony (scena częściowa)")
   else:missing+=1;line(f"• wiersz {n}: brak deklaracji węzła: {src if src not in known else target}")
   continue
  ref=refs.get(attached.get(target))
  if target in invalid or not ref or not ref.startswith("res://") or not ref.lower().endswith(".gd"):
   unknown+=1;continue
  if ref not in script_cache:
   if len(script_cache)>=12:unknown+=1;continue
   try:script_cache[ref]=methods(read(ref[6:]))
   except (ValueError,OSError,UnicodeError):script_cache[ref]=None
  local=script_cache[ref]
  if local is not None and method in local:verified+=1
  else:
   unknown+=1
   if local is not None:line(f"• wiersz {n}: {method} – brak lokalnej deklaracji w {ref[6:]} (może być dziedziczona)")
 out=f"Połączenia sceny: {len(connections)} prostych, pominięte {held}. Metoda docelowa w lokalnym skrypcie: {verified}; brak węzła w statycznych deklaracjach: {missing}; niepotwierdzone: {unknown}; powtórzenia: {duplicates}."
 if rows:out+="\n"+"\n".join(rows)
 if partial:out+="\nScena częściowa lub instancjonowana: nie zgłaszam nieistniejących deklaracji jako pewnego braku."
 return out+"\nTo audyt deklaracji, nie test silnika; nie sprawdzam wbudowanych sygnałów, dziedziczenia ani połączeń tworzonych dynamicznie. Niczego nie zmieniłem."
def run(w,path):
 def read(p,suffix):
  f=safe_path(w.root,p,{suffix})
  with f.open("rb") as stream:raw=stream.read(80001)
  if len(raw)>80000:raise ValueError("limit")
  return raw.decode("utf-8-sig")
 return report(read(path,".tscn"),lambda p:read(p,".gd"))
