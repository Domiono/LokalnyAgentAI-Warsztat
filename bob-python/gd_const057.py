"""Conservative exact top-level numeric GDScript constant edit; proposal only."""
import re,hashlib
from agent import digest
from project_audit052 import read_bytes
from gdscript_guard049 import issue
NUM=r'-?(?:0|[1-9][0-9]{0,8})(?:\.[0-9]{1,6})?'
def request(text):
 m=re.fullmatch(rf'(?iu)(?:zmień|zmien|ustaw)\s+(?:stałą|stala)\s+([A-Za-z_][A-Za-z0-9_]{{0,63}})\s+z\s+({NUM})\s+na\s+({NUM})\s+w\s+pliku\s+([A-Za-z0-9_./-]{{1,160}}\.gd)[?!]?',text.strip())
 return m.groups() if m else None
def repair(source,name,old,new):
 if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]{0,63}',name) or re.search(r'(?i)secret|token|password|credential|private|api[_-]?key|haslo|pin|pesel',name):raise ValueError('name')
 if not re.fullmatch(NUM,old) or not re.fullmatch(NUM,new) or ('.' in old)!=('.' in new) or old==new or '"""' in source or "'''" in source or '\\\n' in source or '\\\r\n' in source:raise ValueError('literal')
 decl=re.compile(r'^[ \t]*const[ \t]+'+re.escape(name)+r'\b',re.M)
 if len(decl.findall(source))!=1:raise ValueError('unique')
 p=re.compile(r'^const[ \t]+'+re.escape(name)+rf'(?:[ \t]*:[ \t]*(int|float))?[ \t]*(=|:=)[ \t]*({NUM})[ \t]*(?:#[^\r\n]*)?(?=\r?$)',re.M)
 hits=list(p.finditer(source))
 if len(hits)!=1 or hits[0][3]!=old:raise ValueError('exact')
 m=hits[0];typ=m[1]
 if typ and (m[2]!='=' or (typ=='float')!=('.' in old)):raise ValueError('type')
 out=source[:m.start(3)]+new+source[m.end(3):]
 if issue(out):raise ValueError('static guard')
 return out
def prepare(w,req):
 name,old,new,path=req;raw=read_bytes(w,path);source=raw.decode('utf-8')
 candidate=repair(source,name,old,new)
 if read_bytes(w,path)!=raw:raise ValueError('source changed')
 p=w.propose(path,candidate,expected=digest(source.replace('\r\n','\n').replace('\r','\n')))
 w.pending[p['proposal']]['exact_old']=hashlib.sha256(raw).hexdigest()
 return p
