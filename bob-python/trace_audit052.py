"""Locate existing project source referenced by a user-selected textual crash log."""
import re
from project_read import scrub
def requested(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|przeanalizuj|zdiagnozuj)\s+(?:log błędu|log bledu|raport błędu|raport bledu|log)\s+(?:z\s+|w\s+)?(?:pliku\s+)?([^\r\n]+?)[?!]?",text.strip())
 if not m:return None
 p=m.group(1).strip().strip('"\x27')
 return p if p.lower().endswith(".txt") else None
def locations(raw,paths):
 # Limit to explicit Python traceback or Godot res:// source references.
 seen=[]
 for line in raw.splitlines()[:2000]:
  for match in re.finditer(r'File\s+"([^"\r\n]{1,400}\.py)",\s+line\s+(\d{1,7})|(?:res://)([^\s()<>:"\r\n]{1,300}\.gd):(\d{1,7})',line):
   ref=match[1] or match[3];number=int(match[2] or match[4]);ref=ref.replace("\\","/")
   if number<1 or ".." in ref.split("/"):continue
   if ref.startswith("./"):ref=ref[2:]
   if match[3] and ref.startswith("/"):continue
   if match[3]:
    matches=[p for p in paths if p==ref]
   else:
    # Absolute log reference is never opened; match unique authorized relative suffix.
    matches=[p for p in paths if p==ref or ref.endswith("/"+p)]
   if len(matches)==1 and (matches[0],number) not in seen:seen.append((matches[0],number))
   if len(seen)>=8:return seen
 return seen
def run(w,log):
 raw=w.read(log);inventory=w.list_inventory();refs=locations(raw,inventory["files"]);out=[]
 for p,n in refs:
  try:
   lines=w.read(p).splitlines()
   if n>len(lines):out.append(f"• {p}:{n} — obecny plik ma mniej wierszy; log może dotyczyć innej wersji.")
   else:out.append(f"• {p}:{n} — "+scrub(lines[n-1])[:160])
  except (ValueError,OSError,UnicodeError):out.append(f"• {p}:{n} — plik niewczytany.")
 intro=f"W logu {log} znalazłem {len(out)} jednoznacznych odwołań do kodu w wybranym projekcie."
 return intro+("\n"+"\n".join(out) if out else "\nNie znalazłem zweryfikowanej ścieżki i wiersza w wybranym projekcie.")+("\nSpis projektu ograniczony." if inventory["truncated"] else "")+"\nTo wskazane miejsce w logu, nie potwierdzona przyczyna awarii. Nic nie uruchomiłem ani nie zapisałem."
