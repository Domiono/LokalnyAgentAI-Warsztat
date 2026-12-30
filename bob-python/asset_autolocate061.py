"""Diagnose explicit missing Godot asset and locate one repairable script autonomously."""
import re
from asset_repair061 import valid_rel,prepare,STALE
import asset_usage061
BAD="Nie przygotowałem poprawki. Potrzebuję jednego brakującego zasobu, jednej jawnej lokalizacji w skrypcie GDScript i jednej dostępnej ścieżki z tą samą nazwą. Nie zgaduję."
PAT=re.compile(r"(?iu)(?:napraw\s+(?:błąd|blad)\s+Godot:\s*(?:Failed loading resource:\s*|(?:nie znaleziono|brakuje)\s+(?:zasobu\s+)?)|(?:napraw|popraw)\s+brak(?:ujący|ujacy)?\s+zas(?:ób|ob|obu)\s+Godot\s+)(?:res://)([A-Za-z0-9_./-]{1,160}\.(?:png|jpg|jpeg|webp|glb|gltf|wav|ogg|tscn|tres))[?!]?")
def request(text):
    m=PAT.fullmatch(text.strip())
    if not m:return None
    return m[1] if valid_rel(m[1]) else ""
def unique_missing_script(w,path):
    if not valid_rel(path):raise ValueError(BAD)
    d={};asset_usage061.run(w,path,d)
    if d["state"]!="missing" or d["limited"] or d["matches"]!=1 or len(d["found"])!=1:raise ValueError(BAD)
    file,line,uid=d["found"][0]
    if uid or not file.lower().endswith(".gd"):raise ValueError(BAD)
    return file,line
def recheck(w,file,path):
    try:
        if unique_missing_script(w,path)[0]!=file:raise ValueError(STALE)
    except (ValueError,OSError,UnicodeError,TypeError,KeyError):raise ValueError(STALE)
def run(w,path):
    file,line=unique_missing_script(w,path)
    p,old,new,number=prepare(w,file,expected_asset=path)
    if number!=line:
        del w.pending[p["proposal"]];raise ValueError(BAD)
    try:recheck(w,file,path)
    except Exception:
        del w.pending[p["proposal"]];raise
    w.pending[p["proposal"]]["asset_autolocate061"]=True
    return p,old,new,line
