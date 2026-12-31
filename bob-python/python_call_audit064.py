"""Static bounded check of explicit calls to earlier simple module-level Python functions."""
import re
from project_audit052 import read_bytes
from python_lexical063 import scan
BAD="Nie potwierdziłem odczytu pliku Python."
ID=r"[A-Za-z_][A-Za-z0-9_]{0,63}"
DEF=re.compile(r"def ("+ID+r")\s*\((.*)\)\s*:")
CALL=re.compile(r"(?:("+ID+r")\s*=\s*)?("+ID+r")\s*\((.*)\)")
PARAM=re.compile(r"("+ID+r")(?:\s*=\s*(.+))?")
KEY=re.compile(r"("+ID+r")\s*=(?!=)\s*(.+)")
ASSIGN=re.compile(r"("+ID+r")\s*(?::[^=]+)?(?:=|\+=|-=|\*=|/=)")
def request(t):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|znajdź|znajdz)\s+(?:argumenty wywołań funkcji|argumenty wywolan funkcji|błędy argumentów|bledy argumentow)\s+w\s+pliku\s+(?:Python\s+)?([A-Za-z0-9_./-]{1,140}\.py)[?!]?",t.strip())
 return m[1] if m else None

def split(s,sep=","):
 # Lexically isolate top-level commas/comments without evaluating expressions.
 q=None;escape=False;depth=0;out=[];start=0
 for i,c in enumerate(s):
  if q:
   if escape:escape=False
   elif c=="\\":escape=True
   elif c==q:q=None
   continue
  if c in "'\"":q=c
  elif c in "([{":depth+=1
  elif c in ")]}":
   depth-=1
   if depth<0:return None
  elif c==sep and depth==0:out.append(s[start:i].strip());start=i+1
 if q or depth:return None
 tail=s[start:].strip()
 if tail:out.append(tail)
 if any(not x for x in out) or len(out)>24:return None
 return out

def logical(s):
 result=[];pieces=[];depth=0;first=0;top=False
 for no,line in enumerate(s.splitlines(),1):
  if not pieces:first=no;top=bool(line) and not line[0].isspace()
  q=None;escape=False;end=len(line)
  for i,c in enumerate(line):
   if q:
    if escape:escape=False
    elif c=="\\":escape=True
    elif c==q:q=None
   else:
    if c in "'\"":q=c
    elif c=="#":end=i;break
    elif c in "([{":depth+=1
    elif c in ")]}":depth-=1
  pieces.append(line[:end].strip())
  if not depth:
   value=" ".join(x for x in pieces if x).strip()
   if value and top:result.append((first,value))
   pieces=[]
 return result

def analyze(s):
 if not isinstance(s,str) or scan(s)[0]!="ok" or any(x in s for x in ('"""',"'''","\\\n","\\\r")):
  return "Kontrola argumentów niepełna: złożone napisy, składnia lub limit odczytu. Nie uruchomiłem kodu."
 signatures={};decorated=False;checked=0;partial=False;issues=[]
 for line,text in logical(s):
  if text.startswith("@"):decorated=True;partial=True;continue
  if text.startswith("def "):
   m=DEF.fullmatch(text)
   name=re.match(r"def ("+ID+r")",text)
   if name:signatures.pop(name[1],None)
   fields=split(m[2]) if m else None
   params=[];optional=set();valid=not decorated and fields is not None
   if valid:
    for x in fields:
     p=PARAM.fullmatch(x)
     if not p or p[1] in params or (optional and p[2] is None) or re.search(r"\blambda\b",x):
      valid=False;break
     params.append(p[1])
     if p[2] is not None:optional.add(p[1])
   if valid and len(signatures)<60:signatures[m[1]]=(params,optional)
   else:partial=True
   decorated=False;continue
  decorated=False
  m=CALL.fullmatch(text)
  if m and m[2] in signatures:
   if checked>=100:partial=True;break
   args=split(m[3]);params,optional=signatures[m[2]]
   if args is None or any(x.startswith("*") or re.search(r"\blambda\b|\bfor\b",x) for x in args):
    partial=True
   else:
    used=set();problems=[];pos=0;keyword=False;valid=True
    for x in args:
     k=KEY.fullmatch(x)
     if k:
      keyword=True;n=k[1]
      if n not in params:problems.append("nieznany argument "+n)
      elif n in used:problems.append("powtórzony argument "+n)
      used.add(n)
     else:
      if keyword:valid=False;break
      if pos>=len(params):
       if "za dużo argumentów pozycyjnych" not in problems:problems.append("za dużo argumentów pozycyjnych")
      else:used.add(params[pos]);pos+=1
    if valid:
     checked+=1
     missing=[p for p in params if p not in used and p not in optional]
     if missing:problems.append("brakuje: "+", ".join(missing))
     if problems:issues.append(f"wiersz {line}, {m[2]}: "+"; ".join(problems)+".")
    else:partial=True
  elif text.startswith(("import ","from ","del ","class ","async def ","exec(")):
   signatures.clear();partial=True
  elif m or not ASSIGN.match(text):partial=True
  ass=ASSIGN.match(text)
  if ass and ass[1] in signatures:signatures.pop(ass[1]);partial=True
 out=[f"Kontrola argumentów Python: sprawdzone wywołania {checked}; kandydaci na błędy {len(issues)}."]+issues[:10]
 if not issues:out.append("Nie wykryłem problemu w sprawdzonych wywołaniach.")
 if partial or len(issues)>10:out.append("Zakres niepełny: pominięte nieobsługiwane definicje, wywołania, przesłonięcia lub limity.")
 out.append("To statyczne sprawdzenie prostych wywołań na poziomie modułu, nie pełny parser, analiza wnętrza funkcji ani test wykonania. Nie uruchomiłem kodu i nie zmieniłem pliku.")
 return "\n".join(out)

def run(chat,path):
 try:return analyze(read_bytes(chat.s.w,path).decode("utf-8-sig"))
 except (OSError,ValueError,TypeError,UnicodeError):return BAD
