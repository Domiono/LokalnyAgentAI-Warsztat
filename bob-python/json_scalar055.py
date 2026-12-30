"""Edit one existing top-level numeric or Boolean setting without inference."""
import json,re,hashlib
from agent import digest
from json_format052 import validate
from project_audit052 import read_bytes
WS=" \t\r\n"
NUMBER=r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?"
def request(text):
 m=re.fullmatch(r"(?iu)ustaw (?:klucz|parametr) ([A-Za-z][A-Za-z0-9_-]{0,63}) w pliku ([A-Za-z0-9_./-]{1,160}\.json) na (.+)",text.strip())
 return m.groups() if m else None
def category(value):
 if value in ("true","false"):return "bool"
 if re.fullmatch(NUMBER,value):return "number"
 return None
def repair(source,key,value):
 if re.search(r"(?i)pass|secret|token|key|auth|credential|permission|admin|security|access|login",key):raise ValueError("Klucz chroniony.")
 if len(value)>64 or not category(value):raise ValueError("Podaj liczbę lub true/false.")
 validate(source)
 dec=json.JSONDecoder(); n=len(source)
 def ws(i):
  while i<n and source[i] in WS:i+=1
  return i
 i=ws(0)
 if source[i:i+1]!="{":raise ValueError("Wymagany obiekt JSON.")
 i=ws(i+1)
 while i<n and source[i]!="}":
  k,end=dec.raw_decode(source,i);start=ws(ws(end)+1);_,end=dec.raw_decode(source,start)
  if k==key:
   old=source[start:end]
   if category(old)!=category(value):raise ValueError("Nie zmieniam typu.")
   if old==value:return source
   out=source[:start]+value+source[end:];validate(out);return out
  i=ws(end)
  if source[i:i+1]=="}":break
  i=ws(i+1)
 raise ValueError("Brak klucza.")
def prepare(w,req):
 key,path,value=req
 raw=read_bytes(w,path);source=raw.decode("utf-8")
 candidate=repair(source,key,value)
 if source==candidate:return None
 if read_bytes(w,path)!=raw:raise ValueError("Plik zmienił się.")
 p=w.propose(path,candidate,expected=digest(source.replace("\r\n","\n").replace("\r","\n")))
 w.pending[p["proposal"]]["exact_old"]=hashlib.sha256(raw).hexdigest()
 return p
