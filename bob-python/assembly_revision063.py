"""Contextual GLB assembly placement change with source-byte identity checks."""
import base64,hashlib,math,re
from program_adapters import safe_path
from glb_assembly063 import build,answer,CAP
BAD="Nie zmieniłem położenia. Najpierw połącz dwa modele GLB w tej rozmowie; użyj aktualnego projektu i niezmienionych oryginałów."
def request(text):
 m=re.fullmatch(r"(?iu)(?:przesuń|przesun|ustaw)\s+drug[ąa]\s+cz[ęe][śs][ćc]\s+(na|o)\s+(-?[0-9]{1,5})/(-?[0-9]{1,5})/(-?[0-9]{1,5})\s*cm[?!]?",text.strip())
 return (m[1],tuple(int(m[i]) for i in (2,3,4))) if m else None
def sha(data):return hashlib.sha256(data).hexdigest()
def anchor(project,paths,raw,shift):
 return {"kind":"project_read","scope":"assembly_revision063","project":project,"paths":list(paths),"hashes":[sha(x) for x in raw],"cm":[round(x*100) for x in shift]}
def handle(chat,a,cmd):
 try:
  if not isinstance(a,dict) or a.get("kind")!="project_read" or a.get("scope")!="assembly_revision063" or a.get("project")!=chat.project_key():raise ValueError(BAD)
  paths=a["paths"];hashes=a["hashes"];prior=a["cm"]
  if not isinstance(paths,list) or len(paths)!=2 or not isinstance(hashes,list) or len(hashes)!=2 or any(not isinstance(h,str) or not re.fullmatch("[a-f0-9]{64}",h) for h in hashes) or not isinstance(prior,list) or len(prior)!=3 or any(type(v) is not int or abs(v)>10000 for v in prior):raise ValueError(BAD)
  mode,xyz=cmd;shift=tuple(v+(prior[i] if mode=="o" else 0) for i,v in enumerate(xyz))
  if any(abs(v)>10000 for v in shift):raise ValueError(BAD)
  p,q=[safe_path(chat.s.w.root,x,{".glb"}) for x in paths]
  if p==q:raise ValueError(BAD)
  with p.open("rb") as f:x=f.read(CAP+1)
  with q.open("rb") as f:y=f.read(CAP+1)
  if [sha(x),sha(y)]!=hashes:raise ValueError(BAD)
  metres=tuple(v/100 for v in shift)
  z,png,r=build(x,y,metres)
  return chat.result("Zmieniłem tylko położenie drugiej części; poprzednie złożenie pozostaje w czacie. "+answer(r),anchor=anchor(a["project"],paths,(x,y),metres),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(z).decode())
 except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,UnicodeError,RecursionError):return chat.result(BAD)
