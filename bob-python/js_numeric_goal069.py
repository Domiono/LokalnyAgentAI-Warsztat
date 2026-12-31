"""Safe numeric evidence for simple JavaScript functions.
Interpret only actual literal node:assert/strict rows via existing bounded
arithmetic evaluator. Never execute, import, or evaluate project JavaScript.
"""
import math,re
from natural_chat import fold
from coding_goal_host068 import authority
from android_id_goal069 import lexical
from android_theme_goal069 import read_bytes
from example_memory059 import digest
from project_audit052 import safe_label
import function_probe059 as probe,example_repair059 as repair
from esm_link_goal069 import facts,manifest_ok,resolve as module_resolve
HOLD="Nie potwierdziłem jednej bezpiecznej poprawki obliczeń JavaScript na podstawie lokalnych prób. Niczego nie zmieniłem."
STALE="Kod, próby lub zakres projektu JavaScript zmieniły się podczas kontroli. Ponów diagnozę."
ID=r"[A-Za-z_][A-Za-z0-9_]{0,47}"
NUM=r"-?(?:0|[1-9][0-9]{0,7})(?:\.[0-9]{1,6})?"
FN=re.compile(r"export[ \t\r\n]+function[ \t]+("+ID+r")[ \t]*\(([A-Za-z0-9_, \t]{1,100})\)[ \t\r\n]*\{[ \t\r\n]*return[ \t]+([A-Za-z0-9_+*/(). \t-]{1,220}?)[ \t]*;[ \t\r\n]*\}")
ASSERT_IMPORT=re.compile(r"import[ \t]+assert[ \t]+from[ \t]+(['\"])node:assert/strict\1[ \t]*;")
IMPORT=re.compile(r"import[ \t]*\{([A-Za-z0-9_, \t]{1,200})\}[ \t]*from[ \t]*(['\"])([./A-Za-z0-9_-]+\.js)\2[ \t]*;")
ASSERT=re.compile(r"assert\.(?:strictEqual|equal)\([ \t]*("+ID+r")[ \t]*\([ \t]*("+NUM+r")(?:[ \t]*,[ \t]*("+NUM+r"))?[ \t]*\)[ \t]*,[ \t]*("+NUM+r")[ \t]*\)[ \t]*;")
def request(text):
 if not isinstance(text,str) or len(text)>300 or authority(text,"diagnosis") is None:return False
 t=fold(text)
 return bool(re.search(r"\b(?:javascript|js|stron\w*|aplikacj\w*|web)\b",t) and re.search(r"\b(?:licz\w*|oblicz\w*|kwot\w*|wynik\w*|sum\w*|sredni\w*|cen\w*|koszt\w*|wzor\w*)\b",t) and re.search(r"\b(?:zle|blad\w*|nieprawidlow\w*|niepoprawn\w*|nie zgadza\w*|nie dziala|bledn\w*)\b",t) and not re.search(r"\b(?:a potem|nastepnie|rownoczesnie|oraz)\b",t))
def name_ok(x):
 return bool(re.fullmatch(ID,x) and x not in probe.RESERVED and x not in ("let","function","export","default","new","delete","typeof","void","switch","case","throw","this","NaN","Infinity","undefined","arguments","enum"))
def test_path(p):
 n=p.rsplit("/",1)[-1]
 return n.endswith((".test.js",".spec.js")) or n.startswith("test_") and n.endswith(".js")
def resolve(path,ref,files):
 target=module_resolve(path,ref,files)
 return target if target is not None and not test_path(target) else None
def skip(s,at):
 while at<len(s) and s[at].isspace():at+=1
 return at
def expression(text,params):
 x=probe.Expression(text,False)
 if any(t not in params and t not in ("+","-","*","/","(",")") and not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,9})?",t) for t in x.tokens):raise ValueError(HOLD)
 # Validate structure without evaluating user code, using safe representative numbers.
 x.evaluate({p:probe.Numeric(2.0,False) for p in params})
 return x
def functions(body):
 if len(body)>80000 or "-----BEGIN " in body or "\0" in body:raise ValueError(HOLD)
 clean=lexical(body);out={};at=skip(clean,0)
 while at<len(clean):
  m=FN.match(clean,at)
  if not m or not name_ok(m[1]) or m[1] in out:raise ValueError(HOLD)
  params=[p.strip() for p in m[2].split(",")]
  if not 1<=len(params)<=2 or len(set(params))!=len(params) or any(not name_ok(p) or p==m[1] for p in params):raise ValueError(HOLD)
  expr=body[m.start(3):m.end(3)]
  if expr!=m[3]:raise ValueError(HOLD)
  x=expression(expr,params);out[m[1]]=(params,expr,m.start(3),m.end(3));at=skip(clean,m.end())
  if len(out)>20:raise ValueError(HOLD)
 if not out:raise ValueError(HOLD)
 return out
def literal_tests(path,body,files):
 if len(body)>80000 or "-----BEGIN " in body or "\0" in body:raise ValueError(HOLD)
 clean=lexical(body);at=skip(clean,0);m=ASSERT_IMPORT.match(body,at)
 if not m:raise ValueError(HOLD)
 at=skip(clean,m.end());bindings={};out=[]
 while at<len(clean):
  m=IMPORT.match(body,at)
  if not m:break
  q=resolve(path,m[3],files)
  if q is None:raise ValueError(HOLD)
  for raw in m[1].split(","):
   t=re.fullmatch("("+ID+r")(?:[ \t]+as[ \t]+("+ID+r"))?",raw.strip())
   if not t:raise ValueError(HOLD)
   name,local=t[1],t[2] or t[1]
   if local=="assert" or local in bindings or not name_ok(name) or not name_ok(local):raise ValueError(HOLD)
   bindings[local]=(q,name)
  at=skip(clean,m.end())
 while at<len(clean):
  m=ASSERT.match(clean,at)
  if not m or m[1] not in bindings:raise ValueError(HOLD)
  row=tuple(float(v) for v in m.groups()[1:] if v is not None)
  out.append((bindings[m[1]],row));at=skip(clean,m.end())
  if len(out)>60:raise ValueError(HOLD)
 if not out or not bindings:raise ValueError(HOLD)
 return out
def same(v,w):
 # node:assert/strict.equal uses Object.is, including signed zero.
 return v==w and (v!=0 or math.copysign(1,v)==math.copysign(1,w))
def evaluate(params,expr,rows):
 x=expression(expr,params);out=[]
 for row in rows:
  if len(row)!=len(params)+1:raise ValueError(HOLD)
  try:value=x.evaluate({p:probe.Numeric(v,False) for p,v in zip(params,row[:-1])}).v
  except (ValueError,ArithmeticError):raise ValueError(HOLD)
  out.append(same(value,row[-1]))
 return out
def inspect(sources):
 files={p for p in sources if p.endswith(".js")}
 tests=sorted(p for p in files if test_path(p))
 if not tests:return None
 if not 2<=len(files)<=30 or set(sources)!=(files|{"package.json"}) or not manifest_ok(sources) or len({p.casefold() for p in files})!=len(files):raise ValueError(HOLD)
 by={};total=0
 for p in tests:
  for key,row in literal_tests(p,sources[p],files):
   by.setdefault(key,[]).append(row);total+=1
   if total>120:raise ValueError(HOLD)
 parsed={};scores={};fail=[]
 for key,rows in by.items():
  p,n=key
  if p not in parsed:parsed[p]=functions(sources[p])
  if n not in parsed[p]:raise ValueError(HOLD)
  params,expr,_,_=parsed[p][n]
  if len(rows)>20:raise ValueError(HOLD)
  # Conflicting independently stated expectations are not a repair proof.
  seen={}
  for row in rows:
   args=tuple((v,math.copysign(1,v)) if v==0 else v for v in row[:-1]);old=seen.get(args)
   if old is not None and not same(old,row[-1]):raise ValueError(HOLD)
   seen[args]=row[-1]
  score=evaluate(params,expr,rows);scores[key]=score
  if not all(score):fail.append(key)
 before=sum(sum(v) for v in scores.values())
 if not fail:return (f"Rozpoznane jawne próby JavaScript: {total}/{total} poprawnych. Nie uruchamiałem kodu.",None,None)
 if len(fail)!=1:raise ValueError(HOLD)
 p,n=fail[0];rows=by[(p,n)];params,expr,a,b=parsed[p][n]
 if len({tuple(row[:-1]) for row in rows})<3 or not repair.diverse(rows):raise ValueError(HOLD)
 wins=[]
 for candidate in set(repair.candidates(expr)):
  try:
   if all(evaluate(params,candidate,rows)):wins.append(candidate)
  except (ValueError,ArithmeticError):continue
 if len(wins)!=1:raise ValueError(HOLD)
 new=sources[p][:a]+wins[0]+sources[p][b:]
 changed=functions(new)
 if set(changed)!=set(parsed[p]) or any(changed[k][:2]!=parsed[p][k][:2] for k in changed if k!=n):raise ValueError(HOLD)
 # Check every literal test against the complete candidate again; no
 # regression in sibling functions or alternate test files is ignored.
 for (path,name),values in by.items():
  params2,expr2,_,_=(changed if path==p else parsed[path])[name]
  if not all(evaluate(params2,expr2,values)):raise ValueError(HOLD)
 answer=f"W {safe_label(p)} funkcja {n} nie zalicza jawnych prób z {len(tests)} lokalnych plików testowych. Przed poprawką {before}/{total}, po jednej sprawdzonej zmianie {total}/{total} prób. Zmieniam tylko wyrażenie wyniku, pozostałe funkcje i testy bez zmian. Sprawdziłem liczby bez uruchamiania JavaScript."
 return answer,p,new
def scan(chat,goal):
 f=facts(chat)
 if f is None:return None
 project,sources,lim=f
 if lim:return HOLD,None,None,None
 try:r=inspect(sources)
 except (ValueError,OSError,TypeError,KeyError,ArithmeticError,RecursionError):return HOLD,None,None,None
 if r is None:return None
 answer,p,new=r
 if new is None:return answer,None,None,None
 if facts(chat)!=f:raise RuntimeError(STALE)
 return answer,p,new,{"project":project,"goal":goal,"files":{q:digest(s) for q,s in sources.items()},"path":p,"new":digest(new)}
def guard(chat,p,new,m):
 import negative_lesson065 as n
 if n.blocked(chat,m["project"],p,read_bytes(chat.s.w,p).decode("utf8"),new):raise ValueError(n.BLOCK)
def handle(chat,goal):
 if not request(goal) or chat.s.w.pending or chat.s.w.groups:return None
 w=chat.s.w;k=None
 try:
  r=scan(chat,goal)
  if r is None:return None
  answer,p,new,m=r
  if new is None or not authority(goal,"diagnosis"):return answer+" Nie zapisałem pliku."
  guard(chat,p,new,m);old=read_bytes(w,p).decode("utf8")
  k=w.propose(p,new,expected=digest(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
  w.pending[k].update(js_numeric069=m,exact_old=digest(old));verify(chat,w.pending[k]);return answer+" Zatwierdź zapis."
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (ValueError,OSError,TypeError,KeyError,UnicodeError):
  if k:w.pending.pop(k,None)
  return HOLD
def verify(chat,row):
 m=row.get("js_numeric069")
 if m is None:return
 try:r=scan(chat,m["goal"])
 except Exception as e:raise ValueError(STALE) from e
 if r is None or r[3] is None or r[3]!=m or r[1]!=row.get("path") or r[2]!=row.get("text"):raise ValueError(STALE)
 guard(chat,r[1],r[2],m)
