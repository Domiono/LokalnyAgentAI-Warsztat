"""One exact plain display/message literal from immediately verified source location."""
import re,hashlib,ast
from agent import digest
from ui_label055 import valid
from project_read import scrub
from project_audit052 import read_bytes
from gdscript_guard049 import issue
BAD="Nie przygotowałem zmiany. Najpierw wybierz znalezione miejsce komunikatu. Obsługuję jeden prosty napis w print(), push_error(), push_warning() lub .text w pliku Python/GDScript, bez interpolacji i ucieczek."
CHANGED="Plik zmienił się od odczytu. Znajdź komunikat ponownie."
Q=r'["„]([^"„”\r\n]{1,120})["”]'
def request(text):
 m=re.fullmatch(r'(?iu)(?:zmień|zmien|zamień|zamien)\s+(?:ten\s+komunikat|ten\s+napis)\s+na\s+'+Q+r'[?!]?',text.strip())
 if m:return None,m[1]
 m=re.fullmatch(r'(?iu)(?:zmień|zmien|zamień|zamien)\s+(?:komunikat|napis)\s+'+Q+r'\s+na\s+'+Q+r'[?!]?',text.strip())
 return m.groups() if m else None
def repair(source,line,old,new,path):
 if not valid(new) or scrub(new)!=new or new==old or '"""' in source or "'''" in source or "\\\n" in source or "\\\r\n" in source or any(scrub(row)!=row for row in source.splitlines()):raise ValueError(BAD)
 ext=path.rsplit(".",1)[-1].lower()
 if ext not in ("py","gd"):raise ValueError(BAD)
 rows=source.splitlines(keepends=True)
 if type(line)is not int or not 1<=line<=len(rows):raise ValueError(BAD)
 orig=rows[line-1];body=orig.rstrip("\r\n")
 # Only these literal-call forms and explicit GDScript .text assignments.
 calls=r"(?:print)" if ext=="py" else r"(?:print|push_error|push_warning)"
 patterns=[rf'^[ \t]*{calls}[ \t]*\([ \t]*(["\'])([^"\'\\\r\n]*)\1[ \t]*\)[ \t]*(?:#.*)?$']
 if ext=="gd":patterns.append(r"""^[ \t]*[A-Za-z_$%][A-Za-z0-9_/$%.]*\.text[ \t]*=[ \t]*(["'])([^"'\\\r\n]*)\1[ \t]*(?:#.*)?$""")
 m=next((x for p in patterns if (x:=re.fullmatch(p,body))),None)
 if m is None or not valid(m[2]) or (old is not None and m[2]!=old) or m[2]==new:raise ValueError(BAD)
 rows[line-1]=orig[:m.start(2)]+new+orig[m.end(2):];candidate="".join(rows)
 if ext=="py":
  # Confirm exact one literal AST change, not apparent source inside an expression/string.
  a,b=ast.parse(source),ast.parse(candidate)
  nodes=[n for n in ast.walk(a) if isinstance(n,ast.Call) and n.lineno==line and isinstance(n.func,ast.Name) and n.func.id=="print" and len(n.args)==1 and isinstance(n.args[0],ast.Constant) and n.args[0].value==m[2] and not n.keywords]
  if len(nodes)!=1:raise ValueError(BAD)
  nodes[0].args[0].value=new
  if ast.dump(a)!=ast.dump(b):raise ValueError(BAD)
 elif issue(candidate):raise ValueError(BAD)
 return candidate,m[2]
def prepare(w,project,a,cmd):
 if w.pending:raise ValueError("Najpierw zakończ poprzednią propozycję.")
 if not isinstance(a,dict) or a.get("kind")!="project_read" or a.get("scope")!="local_text059" or a.get("project")!=project or type(a.get("error_line060"))is not int or not isinstance(a.get("error_sha060"),str):raise ValueError(BAD)
 path=a["path"];line=a["error_line060"];raw=read_bytes(w,path)
 if hashlib.sha256(raw).hexdigest()!=a["error_sha060"]:raise ValueError(CHANGED)
 source=raw.decode("utf-8");candidate,old=repair(source,line,*cmd,path)
 if read_bytes(w,path)!=raw:raise ValueError(CHANGED)
 p=w.propose(path,candidate,expected=digest(source.replace("\r\n","\n").replace("\r","\n")))
 w.pending[p["proposal"]]["exact_old"]=a["error_sha060"]
 return p,old,line
