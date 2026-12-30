"""Find one literal filename by metadata and preserve an unambiguous project-local selection."""
import re
from natural_chat import fold
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)(?:gdzie (?:jest|znajduje się|znajduje sie)|znajdź|znajdz|zlokalizuj)\s+plik\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,119}\.(?:py|js|ts|json|java|kt|cpp|h|c|cs|gd|md|txt|toml|html|css|yaml|yml))[?!]?",text.strip())
 if not m or re.search(r"(?i)secret|credential|password|token|private_key",m[1]):return None
 return m[1]
def follow(text):
 return fold(text.strip()).rstrip(" ?!.") in ("zdiagnozuj znaleziony plik","sprawdz co jest nie tak w znalezionym pliku","sprawdz ten znaleziony plik")
def locate(paths,limited,name):
 hits=sorted(set(p for p in paths if isinstance(p,str) and p.rsplit("/",1)[-1].lower()==name.lower()))
 result=f"Znalezione dokładne nazwy pliku: {len(hits)}."
 for p in hits[:10]:
  result+="\n• "+''.join(c if c.isprintable() else '?' for c in p)[:200]
 if limited or len(hits)>10:result+="\nSpis ograniczony; nie mogę potwierdzić jednoznaczności całego projektu."
 if len(hits)==1 and not limited:
  result+="\nJest jeden plik w sprawdzonym spisie."
  if hits[0].lower().endswith((".json",".gd",".py")):result+=" Możesz napisać „Zdiagnozuj znaleziony plik”."
 elif len(hits)>1:result+="\nWybierz dokładną ścieżkę, nie zgaduję pliku."
 result+="\nSprawdziłem nazwy, bez odczytu treści i zmian."
 return result,hits[0] if len(hits)==1 and not limited else None
def run(w,name):
 r=w.list_inventory(name);return locate(r["files"],r["truncated"],name)
def selected(anchor,project):
 if not isinstance(anchor,dict) or anchor.get("kind")!="project_read" or anchor.get("project")!=project:return None
 path=anchor.get("located_path")
 if not isinstance(path,str) or not path.lower().endswith((".json",".gd",".py")):return None
 return path
