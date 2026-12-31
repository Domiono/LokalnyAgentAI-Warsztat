"""Find a unique local replacement for a declared missing flat Python import.
No execution, dependency installation or speculative external package mapping.
"""
import ast,hashlib,re
from agent import digest
from program_adapters import safe_path
from project_audit052 import read_bytes
from project_read import scrub
from python_lexical063 import scan
from python_startup062 import STD,ALIASES
from dependencies055 import PY_SPEC
BAD="Nie przygotowałem poprawki. Potrzebuję jednego jawnego lokalnego importu i dokładnie jednego pliku zastępczego z odpowiadającymi nazwami."
ID=r"[A-Za-z_][A-Za-z0-9_]{0,63}"
IMPORT=re.compile(r"from ("+ID+r") import ("+ID+r"(?: *, *"+ID+r"){0,7})( *#.*)?")
MODULE=re.compile(ID+r"\.py")
DEF=re.compile(r"(?:def|class) ("+ID+r")\s*\(")
def request(t):
 m=re.fullmatch(r"(?iu)(?:napraw|przygotuj poprawkę|przygotuj poprawke)\s+(?:brakujący|brakujacy) lokalny import ("+ID+r") w (?:pliku )?("+ID+r"\.py)[?!]?",t.strip())
 return m.groups() if m else None
def check(s):
 if len(s.encode("utf-8"))>80000 or "\r" in s.replace("\r\n","") or scan(s)[0]!="ok" or any(x in s for x in ('"""',"'''","\\\n","\\\r","\ufeff")) or any(scrub(x)!=x for x in s.splitlines()):raise ValueError(BAD)
 return ast.parse(s)
def prepare(w,old,entry):
 if w.pending or w.groups or old in STD or old in ALIASES or not MODULE.fullmatch(entry):raise ValueError(BAD)
 def exists(p):return safe_path(w.root,p,must_exist=False).exists()
 if exists(old+".py") or exists(old):raise ValueError(BAD)
 if exists("requirements.txt"):
  for line in read_bytes(w,"requirements.txt").decode("utf-8").splitlines():
   l=line.strip()
   if not l or l.startswith("#"):continue
   m=PY_SPEC.fullmatch(l)
   if not m or m[1].lower().replace("-","_")==old.lower():raise ValueError(BAD)
 raw=read_bytes(w,entry);source=raw.decode("utf-8");tree=check(source)
 lines=source.splitlines(keepends=True)
 matches=[(i,m) for i,l in enumerate(lines) if (m:=IMPORT.fullmatch(l.rstrip("\r\n"))) and m[1]==old]
 target=[n for n in ast.walk(tree) if isinstance(n,ast.ImportFrom) and n.module==old]
 if len(matches)!=1 or len(target)!=1 or target[0] not in tree.body:raise ValueError(BAD)
 i,m=matches[0];names=[v.strip() for v in m[2].split(",")]
 if len(names)!=len(set(names)) or [x.name for x in target[0].names]!=names or any(x.asname for x in target[0].names):raise ValueError(BAD)
 inventory=w.list_inventory();files=sorted(p for p in inventory["files"] if MODULE.fullmatch(p) and p!=entry)
 if inventory["truncated"] or len(files)>24 or len(files)!=len(set(files)):raise ValueError(BAD)
 candidates=[]
 for p in files:
  b=read_bytes(w,p);other=check(b.decode("utf-8"))
  # Only direct module definitions, not nested, imported, or computed symbols.
  values={n.name for n in other.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and not n.decorator_list}
  if set(names)<=values:candidates.append((p,b))
 if len(candidates)!=1:raise ValueError(BAD)
 path,snapshot=candidates[0];new=path[:-3]
 if new==old or exists(new) or read_bytes(w,path)!=snapshot or read_bytes(w,entry)!=raw:raise ValueError(BAD)
 line=lines[i];lines[i]=line[:m.start(1)]+new+line[m.end(1):];result="".join(lines)
 target[0].module=new
 if ast.dump(tree)!=ast.dump(ast.parse(result)):raise ValueError(BAD)
 proposal=w.propose(entry,result,expected=digest(source.replace("\r\n","\n").replace("\r","\n")))
 w.pending[proposal["proposal"]]["exact_old"]=hashlib.sha256(raw).hexdigest()
 return answer(old,new,names,i+1)
def answer(old,new,names,line):
 return f"Znalazłem jeden lokalny plik {new}.py z definicjami: {', '.join(names)}. Proponuję zastąpić import {old} importem {new} w wierszu {line}. To kandydat na naprawę, nie dowód zgodności działania. Sprawdź propozycję i zatwierdź zapis; kodu nie uruchomiłem."
