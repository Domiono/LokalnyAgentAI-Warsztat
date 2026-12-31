"""Save only the self-contained GLB from the immediately preceding local model ZIP."""
import hashlib,io,json,os,re,struct,zipfile
from pathlib import Path
from glb_scene060 import inspect
from program_adapters import safe_path
from artifact_photo import MAX_ZIP
LIMIT=8*1024*1024
BAD="Nie zapisałem modelu. Najpierw utwórz lub otwórz jego wynik w rozmowie i wybierz nową nazwę GLB w katalogu projektu. Nie nadpisuję plików."
def request(t):
 m=re.fullmatch(r"(?iu)(?:zapisz|wyeksportuj) (?:ten|ostatni) model (?:3D )?(?:w|do) (?:projektu|projekcie) jako ([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.glb)[?!]?",t.strip())
 return m[1] if m else None
def extract(archive):
 if not isinstance(archive,bytes) or not 1<=len(archive)<=MAX_ZIP:raise ValueError(BAD)
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  rows=z.infolist();names=[x.filename.casefold() for x in rows]
  if len(rows)>32 or len(set(names))!=len(names) or sum(x.file_size for x in rows)>64*1024*1024:raise ValueError(BAD)
  if any(x.is_dir() or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,119}",x.filename) or x.flag_bits&1 for x in rows):raise ValueError(BAD)
  item=z.getinfo("model.glb")
  if not 28<=item.file_size<=LIMIT:raise ValueError(BAD)
  raw=z.read(item)
 if len(raw)!=item.file_size:raise ValueError(BAD)
 metrics={};inspect(lambda i,n:raw[i:i+n],len(raw),metrics=metrics)
 n=struct.unpack_from("<I",raw,12)[0];doc=json.loads(raw[20:20+n])
 if any(not isinstance(r,dict) or "uri" in r or "bufferView" not in r for r in doc.get("images",[])):raise ValueError(BAD)
 return raw,metrics
def _new_target(root,name):
 p=safe_path(root,name,{".glb"},must_exist=False)
 if p.parent!=Path(root).resolve() or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.glb",name,re.I):raise ValueError(BAD)
 for i,q in enumerate(p.parent.iterdir()):
  if i>=3000:raise ValueError(BAD)
  if q.name.casefold()==name.casefold():raise FileExistsError(name)
 return p
def save(root,name,raw):
 p=_new_target(root,name)
 try:
  with p.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
  if p.read_bytes()!=raw:raise OSError("verification")
 except FileExistsError:raise
 except OSError as e:raise RuntimeError("Nie potwierdziłem zapisu; sprawdź nowy plik w folderze projektu przed ponowieniem.") from e
def latest(chat):
 a=chat.last_anchor()
 if isinstance(a,dict) and a.get("kind")=="local_bundle069":return None
 row=chat.db.execute("SELECT p.archive FROM chat_messages m JOIN chat_media p ON p.message_id=m.id WHERE m.id=(SELECT MAX(id) FROM chat_messages) AND m.role='assistant' AND length(p.archive)>0 AND length(p.archive)<=?",(MAX_ZIP,)).fetchone()
 return row[0] if row else None
def handle(chat,name,archive):
 try:
  from project_model_save_stream069 import stage,save_staged
  with stage(archive) as (staged,size,sha,m):save_staged(chat.s.w.root,name,staged,size,sha)
  return chat.result(f"Zapisałem model w projekcie jako {name}. {size} B; {m['triangles']} trójkątów. Odczytane bajty są identyczne z wynikiem z rozmowy. Nie nadpisano istniejących plików.")
 except FileExistsError:return chat.result("Nie nadpisałem istniejącego pliku. Wskaż nową nazwę GLB.")
 except RuntimeError as e:return chat.result(str(e) if str(e).startswith("Nie potwierdziłem zapisu") else BAD)
 except (ValueError,OSError,TypeError,KeyError,IndexError,zipfile.BadZipFile,struct.error):return chat.result(BAD)
