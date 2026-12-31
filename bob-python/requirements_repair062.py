"""Stage explicit manifest additions for known import-to-distribution aliases; no install."""
import re,hashlib
from dependencies055 import PY_SPEC,visible
from project_audit052 import read_bytes
from project_read import scrub
from python_startup062 import run,norm
from agent import digest
BAD="Nie przygotowałem zmiany. Wymagam prostego istniejącego requirements.txt i rozpoznanej brakującej deklaracji pakietu; niczego nie instaluję."
KNOWN={"PIL":"Pillow","yaml":"PyYAML","bs4":"beautifulsoup4","sklearn":"scikit-learn"}
def request(t):
 m=re.fullmatch(r"(?iu)(?:przygotuj|zaproponuj)\s+poprawkę\s+requirements\.txt\s+dla\s+([A-Za-z0-9_./-]{1,140}\.py)[?!]?",t.strip()) or re.fullmatch(r"(?iu)(?:przygotuj|zaproponuj)\s+poprawke\s+requirements\.txt\s+dla\s+([A-Za-z0-9_./-]{1,140}\.py)[?!]?",t.strip())
 return m[1] if m else None
def candidate(source,unknown):
 if "\ufeff" in source or any(scrub(l)!=l for l in source.splitlines()) or "\r" in source.replace("\r\n",""):raise ValueError(BAD)
 if "\r\n" in source and "\n" in source.replace("\r\n",""):raise ValueError(BAD)
 seen=set()
 for raw in source.splitlines():
  l=raw.strip()
  if not l or l.startswith("#"):continue
  m=PY_SPEC.fullmatch(l)
  if not m or not visible(m[1]):raise ValueError(BAD)
  seen.add(norm(m[1]))
 extra=sorted({KNOWN[v] for v in unknown if v in KNOWN and norm(KNOWN[v]) not in seen})
 if not extra:raise ValueError(BAD)
 nl="\r\n" if "\r\n" in source else "\n"
 return source+(nl if source and not source.endswith(nl) else "")+nl.join(extra)+nl,extra
def prepare(w,entry):
 if w.pending or w.groups:raise ValueError(BAD)
 raw=read_bytes(w,"requirements.txt");source=raw.decode("utf-8")
 info={};run(w,entry,info)
 if not info.get("have"):raise ValueError(BAD)
 next,extra=candidate(source,info["unknown"])
 if read_bytes(w,"requirements.txt")!=raw:raise ValueError(BAD)
 proposal=w.propose("requirements.txt",next,expected=digest(source.replace("\r\n","\n")))
 w.pending[proposal["proposal"]]["exact_old"]=hashlib.sha256(raw).hexdigest()
 return extra
def answer(extra):return "Przygotowałem dopisanie do requirements.txt: "+", ".join(extra)+". Tylko znane mapowania importów; bez ustalania wersji i instalacji. Sprawdź propozycję i zatwierdź zapis. Nieznanych nazw ani istniejących wpisów nie zmieniam."
