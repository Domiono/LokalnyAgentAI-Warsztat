"""Remove earlier top-level duplicate keys only when every repeated value is identical scalar."""
import json,re,hashlib
from agent import digest
from json_format052 import validate
from project_audit052 import read_bytes
from json_scalar055 import NUMBER
def request(text):
 m=re.fullmatch(r"(?iu)(?:usuń|usun)\s+identyczne\s+(?:duplikaty\s+kluczy|powtórzone\s+klucze|powtorzone\s+klucze)\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.json)[?!]?",text.strip())
 return m[1] if m else None
def repair(source):
 if len(source)>80000:raise ValueError("limit")
 def invalid(_):raise ValueError("constant")
 dec=json.JSONDecoder(parse_constant=invalid)
 def ws(i):
  while i<len(source) and source[i] in " \t\r\n":i+=1
  return i
 i=ws(0)
 if source[i:i+1]!='{':raise ValueError("object")
 i+=1;rows={}
 while True:
  begin=i;i=ws(i)
  if source[i:i+1]=='}':
   if rows:raise ValueError("trailing comma")
   i+=1;break
  k,keyend=dec.raw_decode(source,i)
  if not isinstance(k,str):raise ValueError("key")
  i=ws(keyend)
  if source[i:i+1]!=':':raise ValueError("colon")
  start=ws(i+1);value,end=dec.raw_decode(source,start);i=ws(end)
  comma=source[i:i+1]==','
  if not comma and source[i:i+1]!='}':raise ValueError("separator")
  rows.setdefault(k,[]).append((begin,i+1 if comma else None,source[start:end]))
  if not comma:i+=1;break
  i+=1
 if ws(i)!=len(source):raise ValueError("extra")
 remove=[]
 for key,entries in rows.items():
  if len(entries)<2:continue
  if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]{0,63}",key) or re.search(r"(?i)pass|secret|token|key|auth|credential|permission|admin|security|access|login",key):raise ValueError("protected")
  value=entries[-1][2]
  if not (value in ("true","false","null") or re.fullmatch(NUMBER,value)) or any(e[2]!=value for e in entries):raise ValueError("different/non-scalar")
  for start,stop,_ in entries[:-1]:
   if stop is None:raise ValueError("range")
   remove.append((start,stop))
 candidate=source
 for start,stop in sorted(remove,reverse=True):candidate=candidate[:start]+candidate[stop:]
 validate(candidate)
 return candidate,len(remove)
def prepare(w,path):
 raw=read_bytes(w,path);source=raw.decode("utf-8");candidate,count=repair(source)
 if not count:return None,0
 if read_bytes(w,path)!=raw:raise ValueError("changed")
 p=w.propose(path,candidate,expected=digest(source.replace("\r\n","\n").replace("\r","\n")))
 w.pending[p["proposal"]]["exact_old"]=hashlib.sha256(raw).hexdigest()
 return p,count
