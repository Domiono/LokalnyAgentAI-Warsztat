"""Repair a mistaken local-read intent against the immediate real project context."""
import re,hashlib
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from program_adapters import safe_path
from polite_read066 import normalize
import artifact_intent065 as a,readonly_follow065 as f
PREFIX=re.compile(r"(?iu)^(?:nie o to chodzi(?:ł|l)o(?:\s*[,!.]\s*|\s+|$))?(?:(?:chodzi(?:ł|l)o mi o|mia(?:ł|l)(?:em|am) na my(?:ś|s)li|mam na my(?:ś|s)li|chc(?:ę|e) jednak)\s+)?")
LEAD=re.compile(r"^(?:nie o to chodzilo|chodzilo mi o|mialem na mysli|mialam na mysli|mam na mysli|chce jednak)\b")
MISSING="Nie potwierdziłem, którego lokalnego odczytu dotyczy korekta. Podaj plik i co mam sprawdzić."
HOLD="Nie potwierdziłem poprawionego rodzaju odczytu. Nie uruchamiam poleceń ani nie zmieniam plików."
def request(text):
 if not isinstance(text,str) or len(text)>400 or not LEAD.match(fold(text)):return None
 m=PREFIX.match(text)
 if not m or not m.end():return None
 return text[m.end():].strip(" .!?")
def parse(q):
 if sensitive(q) or scrub(q)!=q:return None
 q,blocked=normalize(q)
 if blocked:return None
 s=f.parse(q)
 if s:return q,[(s[0],s[1])],False
 s=a.request(q)
 if s:
  path,kinds,amb=s
  return q,[(k,(path,None) if k=="hash" else (path,)) for k in kinds],amb
 for k,mod in (("csvstructure",a.csv_check053),("glbmeta",a.glb_summary053),("png",a.png_info052),("wav",a.wav_check055),("zip",a.zip_metadata056)):
  path=mod.request(q)
  if path:return q,[(k,(path,))],False
 return None
def previous(chat,anchor):
 if not isinstance(anchor,dict) or anchor.get("project")!=chat.project_key() or anchor.get("kind") not in ("project_read","artifact_intent065","read_correction066"):return None
 rows=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 40").fetchall()
 if len(rows)<2 or rows[0][0]!="assistant" or rows[1][0]!="user" or rows[0][2] or rows[1][2]:return None
 if anchor.get("kind")=="read_correction066":
  source=anchor.get("source","");prior=anchor.get("command","")
  found=False
  for role,content,reset in rows:
   if reset:break
   if role=="user" and hashlib.sha256(content.encode()).hexdigest()==source:found=True;break
  if not found:return None
 else:
  prior=anchor.get("readonly_follow065",rows[1][1]);source=hashlib.sha256(rows[1][1].encode()).hexdigest()
 p=parse(prior)
 if not p or not p[1]:return None
 return p,source
def rewrite(prior,body):
 path=prior[1][0][1][0]
 if sensitive(body) or scrub(body)!=body:return None
 # forbid mixed action wording even when it could masquerade as CSV column.
 if a.BLOCK.search(fold(body)):return None
 direct=parse(body)
 if direct:return direct
 short=f.request("A "+body)
 if short:
  r=f.new_command(prior[0],short)
  if r:return parse(r[0])
  if short[0]=="file" and len(prior[1])==1:
   old_path=path
   if old_path.lower().rsplit(".",1)[-1]==short[1].lower().rsplit(".",1)[-1] and prior[0].count(old_path)==1:
    return parse(prior[0].replace(old_path,short[1]))
 # Existing natural artifact intent chooses the measurement; use only the exact old file.
 if a.PATH.search(body):return None
 return parse("Chciałbym wiedzieć "+body+" w pliku "+path)
def handle(chat,text,body,prior):
 parsed,source=prior;path=parsed[1][0][1][0]
 evidence={"kind":"read_correction066","project":chat.project_key(),"source":source,"command":parsed[0]}
 chat.add("user",text if not sensitive(text) and scrub(text)==text else "[Pominięto prywatną korektę]")
 if not body:return chat.result("Rozumiem, poprzedni odczyt dotyczył pliku "+path+". Napisz, jaki wynik miałeś na myśli, np. inną kolumnę, inny pomiar albo inny plik.",anchor=evidence)
 revised=rewrite(parsed,body)
 if not revised or revised[2]:return chat.result(HOLD,anchor=evidence)
 q,ops,_=revised
 for _,args in ops:
  try:safe_path(chat.s.w.root,args[0],must_exist=False)
  except (ValueError,OSError):return chat.result(HOLD,anchor=evidence)
 outputs=[]
 for kind,args in ops:
  tools={"csv":f.csv_stats054.run,"json":a.json_keys052.run,"hash":a.file_hash055.run,"glb":a.glb_bounds059.run,"csvstructure":a.csv_check053.run,"glbmeta":a.glb_summary053.run,"png":a.png_info052.run,"wav":a.wav_check055.run,"zip":a.zip_metadata056.run}
  try:answer=tools[kind](chat.s.w,*args)
  except (ValueError,OSError,TypeError,UnicodeError,ArithmeticError,RecursionError,AttributeError,IndexError,KeyError):answer=a.BAD
  outputs.append(answer)
 return chat.result("Rozumiem korektę. Sprawdzam: "+q+".\n"+"\n".join(outputs),anchor={**evidence,"command":q})
