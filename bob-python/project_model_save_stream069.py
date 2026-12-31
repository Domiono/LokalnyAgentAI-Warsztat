"""Private staged local GLB save, bounded streaming, exact destination check."""
import contextlib,hashlib,io,json,os,re,struct,tempfile,zipfile
from pathlib import Path
from glb_scene060 import inspect
from artifact_photo import MAX_ZIP
LIMIT=8*1024*1024;CHUNK=65536

@contextlib.contextmanager
def stage(archive):
 from project_model_save064 import BAD
 if not isinstance(archive,bytes) or not 1<=len(archive)<=MAX_ZIP:raise ValueError(BAD)
 with tempfile.TemporaryDirectory(prefix="bob-glb-save-069-") as directory:
  staged=Path(directory)/"model.glb"
  with zipfile.ZipFile(io.BytesIO(archive)) as z:
   rows=z.infolist();names=[x.filename.casefold() for x in rows]
   if len(rows)>32 or len(set(names))!=len(names) or sum(x.file_size for x in rows)>64*1024*1024:raise ValueError(BAD)
   if any(x.is_dir() or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,119}",x.filename) or x.flag_bits&1 for x in rows):raise ValueError(BAD)
   item=z.getinfo("model.glb")
   if not 28<=item.file_size<=LIMIT:raise ValueError(BAD)
   count=0;h=hashlib.sha256()
   with z.open(item,"r") as source,staged.open("xb") as dest:
    while True:
     part=source.read(CHUNK)
     if not part:break
     count+=len(part)
     if count>item.file_size or count>LIMIT:raise ValueError(BAD)
     if dest.write(part)!=len(part):raise OSError("Niepełny zapis tymczasowy.")
     h.update(part)
   if count!=item.file_size or staged.stat().st_size!=count:raise ValueError(BAD)
  metrics={}
  with staged.open("rb") as f:
   def read(offset,n):
    f.seek(offset);data=f.read(n)
    if len(data)!=n:raise ValueError(BAD)
    return data
   inspect(read,count,metrics=metrics)
   n=struct.unpack("<I",read(12,4))[0];doc=json.loads(read(20,n))
   if any(not isinstance(r,dict) or "uri" in r or "bufferView" not in r for r in doc.get("images",[])):raise ValueError(BAD)
  yield staged,count,h.hexdigest(),metrics

def _fingerprint(source,size,dest=None):
 if not 28<=size<=LIMIT:raise OSError("Nieprawidłowy rozmiar modelu.")
 h=hashlib.sha256();remaining=size
 while remaining:
  chunk=source.read(min(CHUNK,remaining))
  if not chunk:raise OSError("Niepełny zapis modelu.")
  remaining-=len(chunk);h.update(chunk)
  if dest is not None and dest.write(chunk)!=len(chunk):raise OSError("Niepełny zapis modelu.")
 if source.read(1):raise OSError("Model zmienił rozmiar.")
 return h.hexdigest()
def save_staged(root,name,staged,size,sha):
 from project_model_save064 import _new_target
 p=_new_target(root,name)
 try:
  if staged.is_symlink() or not staged.is_file() or staged.stat().st_size!=size:raise OSError("model changed")
  with staged.open("rb") as source:
   if _fingerprint(source,size)!=sha:raise OSError("model changed")
  with staged.open("rb") as source,p.open("xb") as dest:
   if _fingerprint(source,size,dest)!=sha:raise OSError("model changed")
   dest.flush();os.fsync(dest.fileno())
  h=hashlib.sha256();remaining=size
  with staged.open("rb") as source,p.open("rb") as dest:
   while remaining:
    n=min(CHUNK,remaining);a=source.read(n);b=dest.read(n)
    if len(a)!=n or a!=b:raise OSError("verification")
    h.update(a);remaining-=n
   if source.read(1) or dest.read(1) or h.hexdigest()!=sha:raise OSError("verification")
 except FileExistsError:raise
 except OSError as e:raise RuntimeError("Nie potwierdziłem zapisu; sprawdź nowy plik w folderze projektu przed ponowieniem.") from e
