"""Private, bounded last-edit journal. Never a model tool or remote upload."""
import hashlib, os, re, secrets, tempfile, unicodedata
from pathlib import Path

LIMIT=80_000

def sha(raw): return hashlib.sha256(raw).hexdigest()

def requested(text):
    folded=''.join(c for c in unicodedata.normalize('NFKD',text.lower().replace('ł','l')) if not unicodedata.combining(c)).strip(' .!?')
    return bool(re.fullmatch(r'(?:prosze )?(?:cofnij|wycofaj|odwroc) (?:ostatnia )?(?:poprawke|zmiane|edycje|zapis)(?: w projekcie)?',folded))

def identity(path):
    stat=path.stat()
    if not stat.st_ino: raise ValueError("Nie można potwierdzić tożsamości pliku.")
    return f"{stat.st_dev}:{stat.st_ino}"

def exact(workspace, path):
    target=workspace.input_godot_path() if path=="project.godot" else workspace.scene_signal_path(path) if path.endswith(".tscn") else workspace.android_manifest_path(path) if path.endswith("AndroidManifest.xml") else workspace.path(path)
    if not target.is_file() or target.stat().st_size>LIMIT:raise ValueError("Plik nie jest dostępny lub przekracza limit.")
    ident=identity(target)
    with target.open('rb') as f:raw=f.read(LIMIT+1)
    if len(raw)>LIMIT or identity(target)!=ident:raise ValueError("Plik zmienił się podczas odczytu.")
    return target,raw,ident

class UndoJournal:
    def __init__(self,db):
        self.db=db
        with db:db.execute("""CREATE TABLE IF NOT EXISTS last_local_edit(id INTEGER PRIMARY KEY CHECK(id=1),nonce TEXT,project TEXT,path TEXT,original BLOB,post TEXT,target TEXT,state TEXT)""")

    def scope(self,w):return str(w.root)+"|"+identity(w.root)

    def invalidate(self):
        with self.db:self.db.execute("DELETE FROM last_local_edit")

    def prepare(self,w,path,original,after):
        if len(original)>LIMIT or len(after)>LIMIT:raise ValueError("Przekroczono limit kopii.")
        nonce=secrets.token_hex(16)
        with self.db:self.db.execute("INSERT OR REPLACE INTO last_local_edit VALUES(1,?,?,?,?,?,?,?)",(nonce,self.scope(w),path,original,sha(after),"","prepared"))
        return nonce

    def verified(self,w,nonce,path,after):
        _,raw,ident=exact(w,path)
        if raw!=after:raise ValueError("Nie potwierdzono treści kopii po zapisie.")
        with self.db:
            row=self.db.execute("UPDATE last_local_edit SET target=?,state='verified' WHERE nonce=? AND project=? AND path=? AND post=? AND state='prepared'",(ident,nonce,self.scope(w),path,sha(raw)))
            if row.rowcount!=1:raise ValueError("Nie potwierdzono zapisu historii cofania.")

    def candidate(self,w):
        row=self.db.execute("SELECT nonce,project,path,original,post,target,state FROM last_local_edit WHERE id=1").fetchone()
        if not row or row[6]!="verified":raise ValueError("Nie ma potwierdzonej ostatniej poprawki do cofnięcia.")
        nonce,scope,path,before,post,target,_=row
        if scope!=self.scope(w):raise ValueError("Ostatnia poprawka dotyczy innego projektu.")
        _,current,ident=exact(w,path)
        if ident!=target or sha(current)!=post:raise ValueError("Plik zmienił się od zapisu. Nie nadpiszę nowszej treści.")
        return nonce,path,before,current

    def propose(self,w):
        if w.pending or w.groups:raise ValueError("Najpierw zapisz lub odrzuć bieżącą propozycję.")
        nonce,path,before,current=self.candidate(w)
        key="undo-"+secrets.token_hex(8)
        w.pending[key]={"path":path,"old":None,"text":before.decode("utf-8"),"undo":nonce}
        return path

    def restore(self,w,key):
        row=w.pending[key]
        nonce,path,before,current=self.candidate(w)
        if row.get("undo")!=nonce or row.get("path")!=path or row["text"].encode()!=before:raise ValueError("Propozycja cofnięcia nie jest aktualna.")
        target,_,ident=exact(w,path)
        name=None
        try:
            with tempfile.NamedTemporaryFile(mode="wb",dir=target.parent,delete=False) as handle:
                name=handle.name;handle.write(before);handle.flush();os.fsync(handle.fileno())
            # Recheck just before replacement; no automatic retry after uncertain I/O.
            _,live,live_id=exact(w,path)
            if live!=current or live_id!=ident:raise ValueError("Plik zmienił się przed cofnięciem.")
            os.replace(name,target)
            _,actual,_=exact(w,path)
            if actual!=before:raise ValueError("Nie potwierdzono cofnięcia po odczycie. Sprawdź plik; zachowałem kopię.")
            with self.db:
                changed=self.db.execute("DELETE FROM last_local_edit WHERE nonce=? AND state='verified'",(nonce,))
                if changed.rowcount!=1:raise ValueError("Nie potwierdzono historii cofania.")
            del w.pending[key]
            return {"path":path,"verified":True,"undo":True}
        finally:
            if name and os.path.exists(name):os.unlink(name)
