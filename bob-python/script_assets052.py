"""Conservative literal Godot resource dependency check, no execution."""
import re
from program_adapters import safe_path,resource_status
from natural_chat import fold

def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:zasoby|zależności|zaleznosci|odwołania|odwolania)\s+(?:skryptu|w\s+pliku)\s+([^\r\n]{1,160}\.gd)[?!]?",text.strip())
 return m.group(1).strip() if m else None

# Only complete, narrowly recognized statements; do not infer calls inside comments,
# string literals, dynamic expressions, triple-quoted strings or escaped paths.
DECL=r"(?:const|var)\s+[A-Za-z_]\w*(?:\s*:\s*[A-Za-z_]\w*)?\s*(?::=|=)\s*"
CALL=re.compile(r"^\s*(?:"+DECL+r"|return\s+)(?:preload|load)\(\s*([\"'])(res://[^\"'\\\r\n]{1,220}|uid://[^\"'\\\r\n]{1,220})\1\s*\)\s*(?:#.*)?$")
EXTENDS=re.compile(r"^\s*extends\s+([\"'])(res://[^\"'\\\r\n]{1,220}|uid://[^\"'\\\r\n]{1,220})\1\s*(?:#.*)?$")
def scan(source):
 if '"""' in source or "'''" in source:return [],True
 refs=[];limited=False
 for n,line in enumerate(source.splitlines(),1):
  if n>3000:limited=True;break
  m=CALL.fullmatch(line) or EXTENDS.fullmatch(line)
  if m:
   refs.append((n,m[2]))
   if len(refs)>=50:limited=True;break
 return refs,limited

def report(source,root):
 refs,limited=scan(source);counts={"exists":0,"missing":0,"uid_requires_engine":0,"excluded_or_invalid":0};rows=[]
 for line,ref in refs:
  state=resource_status(root,ref)["status"];counts[state]=counts.get(state,0)+1
  label={"exists":"istnieje","missing":"brak pliku","uid_requires_engine":"UID wymaga Godot","excluded_or_invalid":"poza zakresem lub niedozwolone"}[state]
  rows.append(f"• wiersz {line}: "+(ref if state!="excluded_or_invalid" else "[odwołanie wyłączone]")+" — "+label)
 out=f"Jawne zależności skryptu Godot: {len(refs)}; istnieje {counts['exists']}; brak {counts['missing']}; niepotwierdzone {len(refs)-counts['exists']-counts['missing']}."
 return out+("\n"+"\n".join(rows[:12]) if rows else "")+("\nKontrola ograniczona." if limited or len(rows)>12 else "")+"\nSprawdziłem tylko proste dosłowne odwołania, nie dynamiczne ścieżki. Nie uruchomiłem Godot ani nie zapisałem zmian."
def run(w,path):
 safe_path(w.root,"project.godot",{".godot"})
 return report(w.read(path),w.root)
