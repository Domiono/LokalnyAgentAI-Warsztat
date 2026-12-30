"""Conservative one-label GDScript edit. Exact match and preview, no model."""
import re,hashlib
from agent import digest
from project_audit052 import read_bytes
from gdscript_guard049 import issue
def request(text):
 m=re.fullmatch(r'(?iu)(?:zamień|zamien|zmień|zmien)\s+napis\s+"([^"\r\n]{1,120})"\s+na\s+"([^"\r\n]{1,120})"\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.gd)[?!]?',text.strip())
 return m.groups() if m else None
def valid(s):return bool(s) and len(s)<=120 and all(c.isalpha() or c in "0123456789 .,!?-:;()/%+" for c in s)
def repair(source,old,new):
 if not valid(old) or not valid(new) or old==new or '"""' in source or "'''" in source or "\\\n" in source or "\\\r\n" in source:raise ValueError("Nieobsługiwany napis lub kontekst.")
 p=re.compile(r"""^[ \t]*(?:[A-Za-z_$%][A-Za-z0-9_/$%.]*\.text)[ \t]*=[ \t]*(["'])([^"'\\\r\n]*)\1[ \t]*(?:#.*)?$""")
 hits=[];off=0
 for line in source.splitlines(keepends=True):
  m=p.fullmatch(line.rstrip("\r\n"))
  if m and m[2]==old:hits.append((off+m.start(2),off+m.end(2)))
  off+=len(line)
 if len(hits)!=1:raise ValueError("Nie ma dokładnie jednego dopasowania .text.")
 i,j=hits[0];candidate=source[:i]+new+source[j:]
 if issue(candidate):raise ValueError("Statyczna kontrola GDScript odrzuca poprawkę.")
 return candidate
def prepare(w,req):
 old,new,path=req;raw=read_bytes(w,path);source=raw.decode("utf-8")
 candidate=repair(source,old,new)
 if read_bytes(w,path)!=raw:raise ValueError("Plik zmienił się.")
 p=w.propose(path,candidate,expected=digest(source.replace("\r\n","\n").replace("\r","\n")))
 w.pending[p["proposal"]]["exact_old"]=hashlib.sha256(raw).hexdigest()
 return p
