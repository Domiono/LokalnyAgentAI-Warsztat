"""Find and propose 2–3 coordinated GDScript resource-reference changes locally."""
import re
from pathlib import Path
from asset_repair061 import valid_rel,candidates,validate_target,STALE
from project_audit052 import read_bytes
from program_adapters import safe_path
from script_assets052 import CALL
from gdscript_guard049 import issue
from project_read import scrub
BAD="Nie przygotowałem grupy. Potrzebuję jednego brakującego zasobu o unikalnej nazwie i jawnych preload/load w 2–3 dostępnych skryptach (do 4 KB zmian). Nie zgaduję przy kilku możliwościach."
def request(text):
 m=re.fullmatch(r"(?iu)(?:napraw|popraw)\s+(?:odwołania|odwolania)\s+do\s+(?:brakującego\s+|brakujacego\s+)?zasobu\s+(?:res://)?([A-Za-z0-9_./-]{1,200})\s+we\s+wszystkich\s+skryptach[?!]?",text.strip())
 return m[1] if m else None
def scan(w,old):
 if not valid_rel(old):raise ValueError(BAD)
 safe_path(w.root,"project.godot",{".godot"})
 new=candidates(w.root,Path(old).name);validate_target(w.root,old,new)
 inv=w.list_inventory()
 if inv["truncated"]:raise ValueError(BAD)
 edits={};original={};count=0;total=0
 needle="res://"+old
 for path in inv["files"]:
  if not path.lower().endswith(".gd"):continue
  raw=read_bytes(w,path);total+=len(raw)
  if total>2*1024*1024:raise ValueError(BAD)
  source=raw.decode("utf-8")
  if needle not in source:continue
  if '"""' in source or "'''" in source or "\\\n" in source or "\\\r\n" in source:raise ValueError(BAD)
  rows=source.splitlines(keepends=True)
  for i,line in enumerate(rows):
   if needle not in line or line.lstrip().startswith("#"):continue
   m=CALL.fullmatch(line.rstrip("\r\n"))
   if not m or m[2]!=needle or scrub(line)!=line:raise ValueError(BAD)
   rows[i]=line[:m.start(2)]+"res://"+new+line[m.end(2):];count+=1
  next="".join(rows)
  if next!=source:
   if issue(next):raise ValueError(BAD)
   original[path]=raw;edits[path]=next
 if not 2<=len(edits)<=3 or sum(map(len,original.values()))>4000:raise ValueError(BAD)
 return new,original,edits,count
def verify_group(w,rows):
 guard=rows[0].get("asset_group063") if rows else None
 if guard is None:return
 try:
  old,new=guard
  found,original,edits,_=scan(w,old)
  if found!=new or set(original)!={r["path"] for r in rows}:raise ValueError(STALE)
  for r in rows:
   if r.get("asset_group063")!=guard or r["original"]!=original[r["path"]] or r["new_text"]!=edits[r["path"]]:raise ValueError(STALE)
 except (OSError,ValueError,TypeError,UnicodeError):raise ValueError(STALE)
def handle(chat,old):
 w=chat.s.w
 if w.pending or w.groups:return chat.result("Najpierw zatwierdź lub odrzuć poprzednią poprawkę.")
 try:
  new,original,edits,count=scan(w,old);rows=w.group_snapshot(list(edits))
  if any(r["original"]!=original[r["path"]] for r in rows):raise ValueError(STALE)
  key=w.propose_group(rows,edits)["proposal"]
  for r in w.groups[key]:r["asset_group063"]=(old,new)
  try:verify_group(w,w.groups[key])
  except Exception:
   del w.groups[key];raise
  return chat.result(f"Sam znalazłem jedną pasującą ścieżkę: res://{new}. Przygotowałem grupę: {len(edits)} skrypty, {count} odwołania. Sprawdź propozycję i zatwierdź zapis razem. Nie przenoszę plików ani nie uruchamiam Godot.")
 except (OSError,ValueError,TypeError,UnicodeError):return chat.result(BAD)
