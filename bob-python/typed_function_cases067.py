"""Bounded typed CSV expression tests; neither imports nor executes project code."""
import re, json, ast
from csv_check053 import parse
from function_probe059 import PATH,safe,NAME
from project_audit052 import read_bytes
from program_adapters import safe_path
BAD="Nie potwierdziłem testów tekstów i warunków. Wymagam jednej prostej funkcji return, CSV z nagłówkami argumentów + expected oraz wartości tekst:, bool:true/false lub int:. Nie uruchamiam projektu."
def need(x):
 if not x:raise ValueError(BAD)
def request(t):
 m=re.fullmatch(r"(?iu)(?:przetestuj|sprawdź|sprawdz)\s+(?:teksty i warunki|warunki|teksty)\s+funkcji\s+w\s+pliku\s+("+PATH+r")\s+z\s+testami\s+(?:z\s+pliku\s+)?([A-Za-z0-9_./-]{1,140}\.csv)[?!]?",t.strip())
 return m.groups() if m else None
def bounded(s):
 need(isinstance(s,str) and len(s)<=300 and all(32<=ord(c)<=126 or c in "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ" for c in s));return s
def typed(s):
 if s.startswith("tekst:"):return bounded(s[6:])
 if s.startswith("bool:"):
  need(s[5:] in ("true","false"));return s[5:]=="true"
 if s.startswith("int:"):
  need(re.fullmatch(r"-?(?:0|[1-9][0-9]{0,7})",s[4:]));return int(s[4:])
 raise ValueError(BAD)
TOKEN=re.compile(r'\s*(?:"[^"\\\r\n]*"|\d{1,8}|[A-Za-z_][A-Za-z_0-9]{0,47}|==|!=|<=|>=|[<>()+.,-])')
METHODS={"strip":(0,False),"lower":(0,False),"upper":(0,False),"startswith":(1,False),"endswith":(1,False),"strip_edges":(0,True),"to_lower":(0,True),"to_upper":(0,True),"begins_with":(1,True),"ends_with":(1,True),"contains":(1,True),"length":(0,True)}
class Parser:
 def __init__(self,body,gd,names):
  need(0<len(body)<=512);self.gd=gd;self.names=set(names);self.t=[];at=0
  while at<len(body):
   m=TOKEN.match(body,at);need(m and len(self.t)<96);self.t.append(m[0].strip());at=m.end()
  self.i=0;self.node=self.expr();need(self.i==len(self.t))
 def take(self,x):
  if self.i<len(self.t) and self.t[self.i]==x:self.i+=1;return True
  return False
 def get(self):
  need(self.i<len(self.t));t=self.t[self.i];self.i+=1;return t
 def expr(self):
  x=self.and_()
  while self.take("or"):x=("or",x,self.and_())
  return x
 def and_(self):
  x=self.not_()
  while self.take("and"):x=("and",x,self.not_())
  return x
 def not_(self):
  return ("not",self.not_()) if self.take("not") else self.cmp()
 def cmp(self):
  x=self.plus()
  for op in ("==","!=","<",">","<=",">=","in"):
   if self.take(op):return (op,x,self.plus())
  return x
 def plus(self):
  x=self.primary()
  while self.take("+"):x=("+",x,self.primary())
  return x
 def primary(self):
  if self.take("("):x=self.expr();need(self.take(")"))
  else:
   t=self.get()
   if t=="len" and not self.gd:need(self.take("("));x=("len",self.expr());need(self.take(")"))
   elif t in self.names:x=("arg",t)
   elif t in (("true","false") if self.gd else ("True","False")):x=("lit",t.lower()=="true")
   elif t.startswith('"'):x=("lit",bounded(json.loads(t)))
   elif t=="-":v=self.get();need(v.isdigit());x=("lit",-int(v))
   elif t.isdigit():x=("lit",int(t))
   else:raise ValueError(BAD)
  while self.take("."):
   n=self.get();need(n in METHODS and METHODS[n][1]==self.gd and self.take("("));args=[]
   if METHODS[n][0]:args.append(self.expr())
   need(self.take(")"));x=("method",n,x,*args)
  return x
def val(n,scope):
 op=n[0]
 if op=="arg":return scope[n[1]]
 if op=="lit":return n[1]
 a=val(n[1],scope) if op!="method" else None
 if op=="not":need(type(a)==bool);return not a
 if op=="and":need(type(a)==bool);return val_bool(n[2],scope) if a else False
 if op=="or":need(type(a)==bool);return True if a else val_bool(n[2],scope)
 if op=="len":need(type(a)==str);return len(a)
 if op=="method":
  k=n[1];s=val(n[2],scope);need(type(s)==str)
  if k in ("strip","strip_edges"):return s.strip(" ")
  if k in ("lower","to_lower"):return bounded(s.lower())
  if k in ("upper","to_upper"):return bounded(s.upper())
  if k=="length":return len(s)
  p=val(n[3],scope);need(type(p)==str)
  return s.startswith(p) if k in ("startswith","begins_with") else s.endswith(p) if k in ("endswith","ends_with") else p in s
 b=val(n[2],scope)
 if op=="+":
  need(type(a)==type(b)==str);return bounded(a+b)
 if op=="in":need(type(a)==type(b)==str);return a in b
 need(type(a)==type(b))
 if op=="==":return a==b
 if op=="!=":return a!=b
 need(type(a)==int)
 return {"<":a<b,">":a>b,"<=":a<=b,">=":a>=b}[op]
def val_bool(n,scope):
 x=val(n,scope);need(type(x)==bool);return x
class Function:
 def __init__(self,path,source):
  need(safe(path) and len(source)<=12000);gd=path.endswith(".gd");rows=[s.rstrip() for s in source.splitlines() if s.strip() and not s.lstrip().startswith("#")]
  if gd:need(rows and rows.pop(0)=="extends RefCounted")
  else:ast.parse(source)
  need(len(rows)==2);m=re.fullmatch(("func" if gd else "def")+r" "+NAME+r"\(([^()]*)\)(?:\s*->\s*(str|String|bool|int))?\s*:",rows[0]);need(m)
  self.params=[];self.types=[];self.ret=m[2]
  for arg in m[1].split(","):
   p=re.fullmatch(r"("+NAME+r")(?:\s*:\s*(str|String|bool|int))?",arg.strip());need(p and p[1] not in self.params and p[1] not in ("len","true","false","True","False","and","or","not","in") and (not gd or p[2]))
   need(p[2]!="str" if gd else p[2]!="String")
   self.params.append(p[1]);self.types.append(p[2])
  need(1<=len(self.params)<=3 and (self.ret in ("String","bool","int") if gd else self.ret in (None,"str","bool","int")))
  r=re.fullmatch(r"[ \t]+return\s+(.+)",rows[1]);need(r);self.node=Parser(r[1],gd,self.params).node
 def call(self,args):
  need(len(args)==len(self.params));kinds={"str":str,"String":str,"bool":bool,"int":int}
  for x,t in zip(args,self.types):
   need(not t or type(x)==kinds[t])
  result=val(self.node,dict(zip(self.params,args)));need(not self.ret or type(result)==kinds[self.ret]);return result
def cases(text,params):
 need(len(text)<=80000);valid=[]
 for sep in (",",";","\t"):
  try:
   rows=parse(text,sep)
   if not rows or rows[0] not in [params+["expected"],params+["wynik"]] or not 2<=len(rows)<=101:continue
   need(all(len(r)==len(params)+1 for r in rows[1:]))
   valid.append([[typed(v) for v in r] for r in rows[1:]])
  except ValueError:continue
 need(len(valid)==1);return valid[0]
def results(path,source,csv):
 f=Function(path,source);rows=cases(csv,f.params);out=[]
 for r in rows:
  try:g=f.call(r[:-1]);out.append("pass" if type(g)==type(r[-1]) and g==r[-1] else "fail")
  except (ValueError,TypeError,ArithmeticError):out.append("unknown")
 return out
def report(path,source,csv):
 out=results(path,source,csv);ok=out.count("pass");fail=out.count("fail")
 issues=[str(i+2) for i,x in enumerate(out) if x=="fail"]
 return f"Testy tekstów i warunków: {ok}/{len(out)} zaliczone; błędne wyniki {fail}; niepotwierdzone {out.count('unknown')}."+("\nNiezgodne rekordy: "+", ".join(issues[:10])+"." if issues else "")+"\nOgraniczona ocena wyrażenia return; bez uruchamiania projektu, bez zmian plików."
def handle(chat,cmd):
 path,csv=cmd
 try:
  p=safe_path(chat.s.w.root,csv,{".csv"})
  with p.open("rb") as f:raw=f.read(80001)
  need(len(raw)<=80000)
  project=chat.project_key();source=read_bytes(chat.s.w,path);answer=report(path,source.decode("utf8"),raw.decode("utf-8-sig"))
  with p.open("rb") as f:live=f.read(80001)
  need(project==chat.project_key() and source==read_bytes(chat.s.w,path) and live==raw)
  return chat.result(answer,anchor={"kind":"project_read","project":project})
 except (OSError,ValueError,TypeError,UnicodeError,ArithmeticError,SyntaxError,RecursionError):return chat.result(BAD)
