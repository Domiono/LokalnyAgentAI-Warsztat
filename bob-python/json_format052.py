"""Model-free formatting of strictly valid JSON, preserving all non-whitespace tokens."""
import json,re
from agent import digest
WS=" \t\r\n"
def request(text):
 m=re.fullmatch(r"(?iu)(?:sformatuj|uporządkuj|uporzadkuj|skompaktuj|minifikuj)\s+(?:json\s+|plik\s+)?([A-Za-z0-9_./-]{1,160}\.json)[?!]?",text.strip())
 if not m:return None
 return m[1],text.strip().lower().startswith(("skompaktuj","minifikuj"))
def validate(source):
 if len(source.encode("utf-8"))>80000:raise ValueError("JSON przekracza limit rozmiaru.")
 def pairs(items):
  seen=set()
  for k,_ in items:
   if k in seen:raise ValueError("JSON ma powtórzone klucze; nie zmieniam.")
   seen.add(k)
  return None
 def reject(_):raise ValueError("Nieprawidłowa stała JSON.")
 try:json.loads(source,object_pairs_hook=pairs,parse_constant=reject)
 except RecursionError:raise ValueError("JSON zbyt złożony.") from None
def compact(source):
 out=[];inside=escape=False
 for c in source:
  if inside:
   out.append(c)
   if escape:escape=False
   elif c=="\\":escape=True
   elif c=='"':inside=False
  elif c=='"':inside=True;out.append(c)
  elif c not in WS:out.append(c)
 return "".join(out)
def format_json(source,minify=False):
 validate(source);raw=compact(source);parts=[];n=0;depth=0;inside=escape=False
 def newline():return "\n"+"  "*depth
 while n<len(raw):
  c=raw[n];n+=1
  if inside:
   parts.append(c)
   if escape:escape=False
   elif c=="\\":escape=True
   elif c=='"':inside=False
   continue
  if c=='"':inside=True;parts.append(c)
  elif c in "[{":
   parts.append(c);depth+=1
   if depth>64:raise ValueError("Zbyt głęboka struktura JSON.")
   if n<len(raw) and raw[n] not in "]}":parts.append(newline())
  elif c in "]}":
   depth-=1
   if n>=2 and raw[n-2] not in "[{":parts.append(newline())
   parts.append(c)
  elif c==",":parts.extend((c,newline()))
  elif c==":":parts.append(": ")
  else:parts.append(c)
 result=(raw if minify else "".join(parts))+"\n"
 if compact(result)!=raw:raise ValueError("Nie potwierdzono zachowania treści.")
 validate(result)
 return result
def prepare(w,req):
 path,minify=req;source=w.read(path);next=format_json(source,minify)
 if source.rstrip()==next.rstrip():return None
 return w.propose(path,next,expected=digest(source))
