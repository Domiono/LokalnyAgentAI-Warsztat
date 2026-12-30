"""Explicit, entirely local transcript export with bounded text and credential masking."""
import re
from natural_chat import fold
from project_read import scrub
HEADER="Bob AI — lokalny zapis rozmowy (TXT)\nOstatnie maks. 40 wiadomości z bieżącego kontekstu. Bez załączników i historii przed zmianą kontekstu. Możliwe skrócenie i maskowanie danych dostępowych; sprawdź przed udostępnieniem.\n"
LIMIT=11000
def requested(text):
 return fold(text).rstrip(" .?!") in ("zapisz rozmowe jako txt","zapisz czat jako txt","eksportuj rozmowe jako txt","zapisz ostatnia rozmowe jako txt")
def safe_text(content):
 if re.search(r"(?is)-----BEGIN [^\n]{0,80}PRIVATE KEY-----",content):return "[ukryto wiadomość mogącą zawierać klucz prywatny]"
 lines=[]
 for line in content.splitlines():
  if re.search(r"(?i)\bBearer\s+\S+|(?:password|haslo|hasło|token|api[_ .-]?key|secret)\s+\S+",line):line="[ukryto wiersz mogący zawierać dane dostępowe]"
  else:line=scrub(line)
  lines.append(re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]","?",line))
 result="\n".join(lines)
 return result[:1200]+("… [skrócono]" if len(result)>1200 else "")
def report(rows):
 out=[];size=len(HEADER);limited=False
 for i in range(len(rows)-1,max(-1,len(rows)-41),-1):
  role,content,reset,kind=rows[i]
  if reset:break
  if i and role=="assistant" and content in ("Usunąłem tę informację z pamięci. Historia rozmowy jest osobna.","Usunąłem zapamiętane informacje. Historia rozmowy jest osobna."):
   from personal_memory import command
   prior=command(rows[i-1][1]) if rows[i-1][0]=="user" else None
   if prior and prior[0] in ("forget","clear"):break
  if role not in ("user","assistant") or not isinstance(content,str):continue
  if kind=="conversation_export" or (role=="user" and requested(content)):continue
  if role=="user":
   from personal_memory import command,command_sensitive
   m=command(content)
   if m and command_sensitive(m):continue
  row=("\nTy: " if role=="user" else "\nBob: ")+safe_text(content)+"\n"
  if size+len(row)+80>LIMIT:limited=True;break
  out.append(row);size+=len(row)
 if not out:return None
 return HEADER+("[Starsze wiadomości pominięto z powodu limitu.]\n" if limited else "")+"".join(reversed(out))
def valid(anchor):
 if not isinstance(anchor,dict) or anchor.get("kind")!="conversation_export":return None
 data=anchor.get("report")
 return data if isinstance(data,str) and data.startswith(HEADER) and len(data)<=LIMIT and len(data.encode("utf-8"))<=48000 else None
