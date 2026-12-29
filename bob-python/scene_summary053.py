"""Model-free read-only summary of explicitly named Godot scene/resource."""
import re
from program_adapters import godot_scene,clean_part
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:zasoby\s+sceny|scenę\s+Godot|scene\s+Godot)\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.(?:tscn|tres))[?!]?",text.strip())
 return m[1] if m else None
def printable(p):
 return p.startswith("res://") and bool(re.fullmatch(r"res://[A-Za-z0-9_./-]{1,150}",p)) and all(clean_part(x) for x in p[6:].split("/"))
def report(d):
 refs=d.get("external_resources",[]);counts={"exists":0,"missing":0,"uid_requires_engine":0,"other":0};missing=[]
 for x in refs:
  p=x.get("path","");status=x.get("status")
  if status in ("exists","missing") and not printable(p):status="other"
  if status not in counts:status="other"
  counts[status]+=1
  if status=="missing" and len(missing)<12:missing.append(p)
 result=f"Scena Godot: deklaracje węzłów: {d.get('node_declarations',0)}; jawne odwołania: {len(refs)} (limit 100).\nIstniejące: {counts['exists']}; brakujące: {counts['missing']}; UID wymagające silnika: {counts['uid_requires_engine']}; pozostałe niepotwierdzone: {counts['other']}."
 if missing:result+="\nBrakujące ścieżki (maks. 12): "+", ".join(missing)+"."
 return result+"\nTo tylko jawne odwołania tekstowe; nie uruchomiłem sceny i niczego nie zmieniłem."
def run(w,path):return report(godot_scene(w.root,path))
