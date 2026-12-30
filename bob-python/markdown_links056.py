"""Conservative local Markdown inline link audit; no network or link contents displayed."""
import re
from pathlib import PurePosixPath
from project_audit052 import read_bytes
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz)\s+(?:linki|odnośniki|odnosniki)\s+(?:markdown\s+)?w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.md)[?!]?",text.strip())
 return m[1] if m else None
LINK=re.compile(r"(?<!\\)\[[^\[\]\\]{1,200}\]\(([^\s()<>]{1,240})\)")
FENCE=re.compile(r"^ {0,3}(`{3,}|~{3,})")
def classify(path,target,exists):
 if re.match(r"(?i)^(?:https?:)?//",target):return "external"
 if target.startswith("#"):return "anchor"
 if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:",target):return "unknown"
 # No URL decoding or traversals; fragment checked only as a file, not anchor.
 name=re.split(r"[?#]",target,1)[0].removeprefix("./")
 if not re.fullmatch(r"[A-Za-z0-9_./-]{1,200}",name) or any(x in (".","..","") or x.startswith(".") or re.search(r"(?i)secret|credential|password|token|private_key",x) for x in name.split("/")):return "unknown"
 if not re.search(r"\.[A-Za-z0-9]{1,12}$",name):return "unknown"
 dest=str(PurePosixPath(path).parent/name)
 try:return "found" if exists(dest) else "missing"
 except (OSError,ValueError):return "unknown"
def report(source,path,exists):
 if len(source)>80000:raise ValueError("limit")
 counts={k:0 for k in ("found","missing","external","anchor","unknown")}
 missing=[];fence="";comment=False;limited=False;n=0
 for line_no,line in enumerate(source.splitlines(),1):
  if line_no>5000:limited=True;break
  marker=FENCE.match(line)
  if fence:
   if marker and marker[1][0]==fence[0] and len(marker[1])>=len(fence) and not line[marker.end():].strip():fence=""
   continue
  if comment or "<!--" in line:
   comment="-->" not in line
   continue
  if marker:fence=marker[1];continue
  if line.startswith(("    ","\t")) or "`" in line or "\\" in line:continue
  for m in LINK.finditer(line):
   if n>=60:limited=True;break
   n+=1;k=classify(path,m[1],exists);counts[k]+=1
   if k=="missing" and len(missing)<12:missing.append(line_no)
  if limited:break
 out=f"Jawne linki Markdown: {n}; lokalne dostępne {counts['found']}, brak pliku {counts['missing']}, zewnętrzne {counts['external']}, kotwice {counts['anchor']}, niepotwierdzone {counts['unknown']}."
 if missing:out+="\nBrak pliku w wierszach: "+", ".join(map(str,missing))+"."
 if limited or counts["missing"]>len(missing):out+="\nKontrola skrócona."
 return out+"\nTylko proste odnośniki i obrazy poza blokami kodu; nie sprawdzam kotwic, zewnętrznych stron ani pełnej składni Markdown. Niczego nie pobrałem, nie wysłałem ani nie zmieniłem."
def run(w,path):
 return report(read_bytes(w,path).decode("utf-8-sig"),path,lambda p:safe_path(w.root,p,must_exist=False).is_file())
