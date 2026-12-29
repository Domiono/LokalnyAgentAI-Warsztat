"""Bounded read-only project verification. No inference, network, or file writes."""
import ast,hashlib,json,re
from pathlib import Path
from natural_chat import fold
from gdscript_guard049 import issue
LIMIT=40
MAX_BYTES=2_000_000
MAX_FILE=80_000
def command(text):
 t=fold(text).rstrip(" ?!.")
 if t in ("sprawdz skladnie projektu","sprawdz skladnie wszystkich plikow","sprawdz bledy skladni w projekcie"):return ("syntax",)
 # Everyday read-only questions, never broad repair or deletion intents.
 t2=re.sub(r"\s*,\s*"," ",t)
 if re.fullmatch(r"(?:(?:mozesz mi |mozesz |prosze )?sprawdz(?:ic)? )?czy (?:w projekcie|w plikach projektu|w moim projekcie) (?:sa|mam) bledy skladni(?:owe)?",t2):return ("syntax",)
 if re.fullmatch(r"(?:(?:mozesz mi |mozesz |prosze )?sprawdz(?:ic)? )?czy (?:w projekcie|w plikach projektu|w moim projekcie) (?:sa|mam) (?:identyczne pliki|duplikaty plikow|powtarzajace sie pliki)",t2):return ("duplicates",)
 if re.fullmatch(r"(?:(?:mozesz|prosze) )?(?:znajdz|sprawdz) (?:czy mam |czy sa )?(?:identyczne|powtarzajace sie) pliki w (?:moim )?projekcie",t2):return ("duplicates",)

 if t in ("znajdz identyczne pliki projektu","znajdz duplikaty plikow projektu","sprawdz powtarzajace sie pliki projektu"):return ("duplicates",)
 m=re.fullmatch(r"(?iu)(?:porównaj|porownaj)\s+pliki\s+(.+?)\s+(?:i|oraz)\s+(.+?)[?!]?",text.strip())
 if m:
  p,q=(v.strip().strip('"\x27') for v in m.groups())
  if p!=q and all(re.fullmatch(r"[^\r\n]{1,160}\.[A-Za-z0-9]{1,8}",x) for x in (p,q)):return ("compare",p,q)
 return None
def read_bytes(w,path):
 p=w.path(path)
 with p.open('rb') as f:raw=f.read(MAX_FILE+1)
 if len(raw)>MAX_FILE:raise ValueError("Plik przekracza limit odczytu.")
 return raw
def safe_label(x):return ''.join(c if c.isprintable() else '?' for c in x)[:160]
def batched(w,kind):
 inventory=w.list_inventory();eligible=[p for p in inventory["files"] if kind!="syntax" or Path(p).suffix.lower() in (".py",".gd",".json")]
 scanned=failed=total=0;limited=inventory["truncated"] or len(eligible)>LIMIT;rows=[]
 for path in eligible[:LIMIT]:
  try:
   raw=read_bytes(w,path)
   if total+len(raw)>MAX_BYTES:limited=True;break
   total+=len(raw);scanned+=1;rows.append((path,raw))
  except (OSError,ValueError):failed+=1
 return rows,failed,limited
def syntax(w):
 rows,failed,limited=batched(w,"syntax");ok=partial=bad=0;issues=[]
 for path,raw in rows:
  try:
   source=raw.decode("utf-8");ext=Path(path).suffix.lower()
   if ext==".gd":
    problem=issue(source)
    if problem:bad+=1;issues.append(safe_label(path)+": "+problem[:100])
    else:partial+=1
   elif ext==".py":ast.parse(source);ok+=1
   else:
    def reject(s):raise ValueError("Niedozwolona stała JSON.")
    json.loads(source,parse_constant=reject);ok+=1
  except (SyntaxError,ValueError,RecursionError) as e:
   bad+=1;line=getattr(e,"lineno",None);issues.append(safe_label(path)+(f": wiersz {line}" if line else ": błąd składni lub kodowania"))
 return f"Kontrola projektu bez modelu: odczytano {len(rows)} plików. Poprawna składnia: {ok}; ograniczona kontrola GDScript bez wykrytej usterki: {partial}; błędy: {bad}; nieodczytane: {failed}."+("\n"+"\n".join("• "+x for x in issues[:8]) if issues else "")+("\nWynik ograniczony do części projektu." if limited or failed or len(issues)>8 else "")+"\nNie uruchomiłem kodu ani nie zmieniłem projektu."
def duplicates(w):
 rows,failed,limited=batched(w,"duplicates");groups={}
 for p,raw in rows:groups.setdefault((len(raw),hashlib.sha256(raw).digest()),[]).append((p,raw))
 matches=[]
 for group in groups.values():
  # byte equality after hash, not a similarity claim
  if len(group)>1 and all(raw==group[0][1] for _,raw in group):matches.append([safe_label(p) for p,_ in group])
 out=f"Sprawdziłem bajtowo {len(rows)} plików. Grupy identyczne: {len(matches)}; nieodczytane: {failed}."
 for group in matches[:6]:out+="\n• "+" = ".join(group[:4])+(" (+ kolejne)" if len(group)>4 else "")
 if limited or failed or len(matches)>6:out+="\nWynik ograniczony, nie jest pełnym spisem projektu."
 return out+"\nNie usunąłem ani nie zmieniłem żadnego pliku."
def compare(w,a,b):
 first,second=read_bytes(w,a),read_bytes(w,b)
 head=f"Porównanie plików {safe_label(a)} ({len(first)} B) i {safe_label(b)} ({len(second)} B): "
 if first==second:return head+"Identyczne bajtowo. Nie zmieniono plików."
 offset=next((i for i,(x,y) in enumerate(zip(first,second)) if x!=y),min(len(first),len(second)))
 # Report exact difference location without exposing potentially private content.
 line=first[:offset].count(b"\n")+1
 return head+f"Różne bajtowo. Pierwsza różnica przy bajcie {offset+1}, w wierszu {line} pierwszego pliku. SHA-256: {hashlib.sha256(first).hexdigest()[:16]}… / {hashlib.sha256(second).hexdigest()[:16]}…. Nie zmieniono plików."
def run(w,cmd):
 if cmd[0]=="syntax":return syntax(w)
 if cmd[0]=="duplicates":return duplicates(w)
 return compare(w,*cmd[1:])
