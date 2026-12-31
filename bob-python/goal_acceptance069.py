"""Evaluate explicit acceptance criteria against the *historical* typed goal evidence."""
import re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub

LEAD=re.compile(r"^(?:czy (?:te|poprzednie|zapisane) wyniki spelniaja (?:warunki|wymagania):\s*|porownaj (?:te|poprzednie|zapisane) wyniki z (?:warunkami|wymaganiami):\s*|(?:(?:a |to )?czy |(?:sprawdz|ocen|ustal),? czy )(?:wedlug|na podstawie) (?:tych|poprzednich|ostatnich|zapisanych) (?:wynikow|pomiarow|odczytow),?\s*(?:ze )?)")
HOLD="Nie potwierdziłem kryteriów lub zapisanego wyniku kontroli. Niczego nie odczytałem ponownie ani nie zmieniłem. Podaj warunki i nazwy plików z ostatniego potwierdzonego planu."
PATH=re.compile(r"(?:plik )?([A-Za-z0-9_./-]{1,160})\s+(.+)",re.I)
CMP=r"(?:(co najmniej|minimum|przynajmniej|co najwyzej|maksymalnie|nie wiecej niz|mniej niz|wiecej niz|dokladnie|rowne) )?"
OP={"co najmniej":">=","minimum":">=","przynajmniej":">=","co najwyzej":"<=","maksymalnie":"<=","nie wiecej niz":"<=","mniej niz":"<","wiecej niz":">"}
# Exact report fields (not a number extracted from arbitrary prose).
METRICS=(
 ("png","wymiary",r"(?:wymiary |rozdzielczosc )?"+CMP+r"([0-9]{1,8})\s*(?:x|×|na)\s*([0-9]{1,8})(?: (?:px|pikseli))?",r"^png: ([0-9]+) × ([0-9]+) pikseli;"),
 ("wav","kanały",CMP+r"([0-9]{1,8}) (?:kanal|kanaly|kanalow)",r"^wav pcm 16-bit: ([0-9]+) kanal\(y\),"),
 ("wav","Hz",r"(?:czestotliwosc )?"+CMP+r"([0-9]{1,8}) hz",r"^wav pcm 16-bit: [0-9]+ kanal\(y\), ([0-9]+) hz,"),
 ("csvstructure","kolumny",CMP+r"([0-9]{1,8}) (?:kolumna|kolumny|kolumn)",r"^csv: separator [^;]+; kolumny ([0-9]+);"),
 ("csvstructure","rekordy",CMP+r"([0-9]{1,8}) (?:rekord|rekordy|rekordow)(?: danych)?",r"^csv: separator [^;]+; kolumny [0-9]+; rekordy danych ([0-9]+);"),
 ("json","powtórzone klucze",CMP+r"([0-9]{1,8}) (?:powtorzone klucze|powtorzonych kluczy|powtorzony klucz)",r"^powtorzone klucze w tych samych obiektach json: ([0-9]+)\."),
)
def looks(text):
 return isinstance(text,str) and LEAD.match(" ".join(fold(text).split())) is not None
def parse(text):
 if not looks(text) or len(text)>800 or sensitive(text) or scrub(text)!=text:return None
 raw=" ".join(text.split()).rstrip(" .!?")
 # Input grammar before path is Polish only; preserve exact ASCII file names.
 m=LEAD.match(fold(raw))
 if not m:return None
 # NFKD may decompose nonordinary letters; verify alignment before slicing.
 prefix=raw[:m.end()]
 if fold(prefix).strip()!=fold(raw)[:m.end()].strip():return None
 parts=re.split(r"(?iu)\s*(?:,\s*(?:a\s+)?|\s+(?:i|oraz)\s+)",raw[m.end():])
 if not 1<=len(parts)<=6:return None
 out=[]
 for part in parts:
  p=PATH.fullmatch(part.strip())
  if not p:return None
  path,body=p.groups()
  if fold(path) in ("ma","miec","jego","ona","on","ten","ta","to"):return None
  if not re.fullmatch(r"[A-Za-z0-9_./-]+\.(?:png|wav|csv|json)",path,re.I) or any(x in (".","..","") for x in path.split("/")):return None
  if fold(body)=="nie ma powtorzonych kluczy":body="ma 0 powtorzonych kluczy"
  if not re.match(r"^(?:ma|mial|miala|powinien miec|powinna miec|miec) ",fold(body)):return None
  body=re.sub(r"^(?:ma|mial|miala|powinien miec|powinna miec|miec) ","",fold(body))
  if body in ("brak powtorzonych kluczy","zero powtorzonych kluczy","bez powtorzonych kluczy"):body="0 powtorzonych kluczy"
  hit=None
  for tool,label,pattern,evidence in METRICS:
   mm=re.fullmatch(pattern,body)
   if mm:
    if hit is not None:return None
    vals=tuple(int(x) for x in mm.groups()[1:])
    if len(vals)==2 and not all(vals):return None
    hit=(path,tool,label,OP.get(mm[1],"="),vals,evidence)
  if not hit or not path.lower().endswith({"png":".png","wav":".wav","csvstructure":".csv","json":".json"}[hit[1]]):return None
  if any(item[:3]==hit[:3] for item in out):return None
  out.append(hit)
 return out
def render(criteria,steps,reports):
 lines=[];passed=failed=unknown=0
 for path,tool,label,op,want,pattern in criteria:
  evidence=[fold(report) for step,report in zip(steps,reports) if step.path==path and step.kind==tool]
  values=[]
  for report in evidence:
   if tool=="json" and report.startswith(fold(path)+": "):report=report[len(fold(path))+2:]
   hit=re.search(pattern,report)
   if hit:values.append(tuple(int(x) for x in hit.groups()))
  actual=values[0] if len(evidence)==len(values)==1 else None
  target=" × ".join(str(x) for x in want)
  if actual is None:
   unknown+=1;lines.append(f"• {path} — {label} {op} {target}: NIEPOTWIERDZONE (brak dokładnego pomiaru).");continue
  good=all((x>=y if op==">=" else x<=y if op=="<=" else x<y if op=="<" else x>y if op==">" else x==y) for x,y in zip(actual,want))
  passed+=good;failed+=not good
  lines.append(f"• {path} — {label} {op} {target}: {'SPEŁNIONE' if good else 'NIESPEŁNIONE'} (odczyt: {' × '.join(str(x) for x in actual)}).")
 return f"Według zapisanych odczytów: spełnione {passed}, niespełnione {failed}, niepotwierdzone {unknown}.\n"+"\n".join(lines)+"\nOceniłem tylko podane kryteria na podstawie wcześniejszych lokalnych odczytów, nie bieżącą zawartość ani pełną poprawność plików. Niczego nie odczytałem ponownie ani nie zmieniłem."
