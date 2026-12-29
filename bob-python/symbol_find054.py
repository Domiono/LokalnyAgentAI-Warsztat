"""Find exact named declaration candidates in Python/GDScript, never execute code."""
import re,hashlib
from project_audit052 import read_bytes, safe_label, LIMIT, MAX_BYTES

_COMMAND=re.compile(r"(?iu)(?:gdzie\s+jest|znajdź|znajdz|pokaż|pokaz)\s+(?:definicj(?:a|ę|e)\s+)?(?:funkcj(?:a|ę|e)|metod(?:a|ę|e))\s+([A-Za-z_][A-Za-z0-9_]{0,79})(?:\s+w\s+projekcie)?[?!]?")
def request(text):
 m=_COMMAND.fullmatch(text.strip())
 return m.group(1) if m else None

def declarations(source, name, ext):
 # Read line by line, tracking triple quotes, normal quoted strings and comments.
 # Return locations only, never a potentially sensitive signature or literal.
 pattern=re.compile(r'^\s*(?:async\s+)?def\s+([A-Za-z_]\w*)\s*\(' if ext==".py" else r'^\s*(?:static\s+)?func\s+([A-Za-z_]\w*)\s*\(')
 result=[]; state=""; incomplete=False
 for number,line in enumerate(source.splitlines(),1):
  if number>5000:incomplete=True;break
  if not state:
   m=pattern.match(line)
   if m and m.group(1)==name:result.append(number)
  i=0
  while i<len(line):
   c=line[i]
   if state:
    if c=="\\":i+=2;continue
    if line.startswith(state,i):i+=len(state);state="";continue
    i+=1;continue
   if c=="#":break
   if c in ("'",'"'):
    state=c*3 if line.startswith(c*3,i) else c
    i+=len(state);continue
   i+=1
  if len(state)==1:
   # Invalid/multiline single quote, unsupported continuation: suppress later
   # candidates until a matching delimiter, rather than invent a declaration.
   incomplete=True
 return result,incomplete or bool(state)

def run(w,name,details=None):
 inv=w.list_inventory();files=[p for p in inv["files"] if p.lower().endswith((".py",".gd"))]
 scanned=failed=total=0;limited=inv["truncated"] or len(files)>LIMIT;rows=[];matches=0
 for p in files[:LIMIT]:
  try:
   raw=read_bytes(w,p)
   if total+len(raw)>MAX_BYTES:limited=True;break
   total+=len(raw);s=raw.decode("utf-8-sig");scanned+=1
   if "-----BEGIN " in s and "PRIVATE KEY-----" in s:limited=True;continue
   lines,partial=declarations(s,name,".py" if p.lower().endswith(".py") else ".gd");limited|=partial
   for n in lines:
    matches+=1
    if len(rows)<12:
     rows.append(f"• {matches}. {safe_label(p)}:{n}")
     if details is not None:details.append({"path":p,"line":n,"sha":hashlib.sha256(raw).hexdigest()})
  except (ValueError,OSError,UnicodeError):failed+=1
 return f"Kandydaci deklaracji funkcji {name}: {matches}. Sprawdzono {scanned} plików Python/GDScript; niedostępne: {failed}."+("\n"+"\n".join(rows) if rows else "")+("\nWynik ograniczony; część deklaracji mogła pozostać niewykryta." if limited or failed or matches>12 else "")+"\nOdczyt tekstowy, bez uruchamiania kodu i bez zmian."
