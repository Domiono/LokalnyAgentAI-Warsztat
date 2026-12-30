"""Check external glTF 2.0 references using project file metadata only."""
import re,json
from pathlib import PurePosixPath
from program_adapters import safe_path
from json_format052 import validate
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz)\s+(?:zasoby|odwołania|odwolania|tekstury i bufory)\s+(?:modelu\s+)?gltf\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.gltf)[?!]?",text.strip())
 return m[1] if m else None
def local(path,uri):
 if not isinstance(uri,str) or len(uri)>300:return None
 u=uri.replace("%20"," ").removeprefix("./")
 if not re.fullmatch(r"[A-Za-z0-9_./ -]{1,240}",u):return None
 if any(not p or p.startswith(".") or re.search(r"(?i)secret|credential|password|token|private_key",p) for p in u.split("/")):return None
 return str(PurePosixPath(path).parent/u)
def report(text,path,size):
 validate(text);doc=json.loads(text)
 if not isinstance(doc,dict) or not isinstance(doc.get("asset"),dict) or doc["asset"].get("version")!="2.0":raise ValueError("version")
 counts={k:0 for k in ("ok","missing","short","embedded","unknown")}
 details=[];total=0
 for category in ("buffers","images"):
  rows=doc.get(category,[])
  if not isinstance(rows,list) or len(rows)>100:raise ValueError("limit")
  for i,obj in enumerate(rows):
   total+=1;uri=obj.get("uri") if isinstance(obj,dict) else None
   label=category+"["+str(i)+"]"
   if isinstance(uri,str) and uri.startswith("data:") or category=="images" and isinstance(obj,dict) and uri is None and type(obj.get("bufferView")) is int:
    counts["embedded"]+=1;continue
   p=local(path,uri)
   if p is None:counts["unknown"]+=1;continue
   try:n=size(p)
   except (OSError,ValueError):counts["unknown"]+=1;continue
   if n is None:counts["missing"]+=1;state="brak"
   elif type(n) is not int or n<0:counts["unknown"]+=1;continue
   elif category=="buffers":
    declared=obj.get("byteLength")
    if type(declared) is not int or declared<0:counts["unknown"]+=1;continue
    if n<declared:counts["short"]+=1;state=f"za krótki ({n} B < {declared} B)"
    else:counts["ok"]+=1;continue
   else:counts["ok"]+=1;continue
   if len(details)<12:details.append("• "+label+" — "+p+": "+state)
 out=f"glTF 2.0: odwołania {total}; lokalne dostępne {counts['ok']}, brak pliku {counts['missing']}, za krótkie bufory {counts['short']}, osadzone deklaracje {counts['embedded']}, niepotwierdzone {counts['unknown']}."
 if details:out+="\n"+"\n".join(details)
 if counts["missing"]+counts["short"]>len(details):out+="\nLista skrócona."
 return out+"\nTylko metadane plików i deklaracji; bez pobierania URI, dekodowania grafik, walidacji geometrii czy zmiany projektu."
def run(w,path):
 p=safe_path(w.root,path,{".gltf"})
 with p.open("rb") as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError("limit")
 def size(rel):
  r=safe_path(w.root,rel,must_exist=False)
  return r.stat().st_size if r.is_file() else None
 return report(raw.decode("utf-8"),path,size)
