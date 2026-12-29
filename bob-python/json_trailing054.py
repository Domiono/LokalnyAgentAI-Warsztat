"""Repair strictly trailing commas, preserving every other character."""
import re
from agent import digest
from json_format052 import validate
from project_audit052 import read_bytes
WS=" \t\r\n"
def request(text):
 m=re.fullmatch(r"(?iu)(?:usuń|usun|napraw)\s+(?:(?:zbędne|zbedne)\s+)?(?:końcowe|koncowe)\s+przecinki\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.json)[?!]?",text.strip())
 return m.group(1) if m else None

def repair(source):
 if len(source.encode("utf-8"))>80000:raise ValueError("JSON przekracza limit.")
 out=[];inside=escape=False;prev="";removed=0;depth=0
 for i,c in enumerate(source):
  if inside:
   out.append(c)
   if escape:escape=False
   elif c=="\\":escape=True
   elif c=='"':inside=False;prev=c
   continue
  if c=='"':inside=True;out.append(c);continue
  if c in "{[":
   depth+=1
   if depth>64:raise ValueError("Zbyt głęboka struktura.")
  elif c in "}]":depth-=1
  if c==",":
   j=i+1
   while j<len(source) and source[j] in WS:j+=1
   if j<len(source) and source[j] in "}]" and prev and prev not in "{[,:":
    removed+=1;prev=c;continue
  out.append(c)
  if c not in WS:prev=c
 candidate="".join(out)
 validate(candidate)
 if not removed:return source,0
 if len(source)-len(candidate)!=removed:raise ValueError("Niepotwierdzona zmiana.")
 return candidate,removed

def prepare(w,path):
 raw=read_bytes(w,path);source=raw.decode("utf-8")
 candidate,count=repair(source)
 if count==0:return None,0
 if read_bytes(w,path)!=raw:raise ValueError("Plik zmienił się po odczycie.")
 proposal=w.propose(path,candidate,expected=digest(source.replace("\r\n","\n").replace("\r","\n")))
 return proposal,count
