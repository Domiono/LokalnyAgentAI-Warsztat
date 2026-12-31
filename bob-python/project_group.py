"""Review and apply bounded, existing-text-file groups. No code execution.

Each replacement is atomic on the local filesystem. A group is NOT a
filesystem transaction: exceptions trigger best-effort rollback, and an
external process or power loss can interrupt it. Never overwrite an
externally modified file during rollback; keep its verified backup.
"""
import hashlib, os, stat, tempfile, secrets
from pathlib import Path

def sha(raw): return hashlib.sha256(raw).hexdigest()

def snapshot(workspace, rel):
    p=workspace.path(rel)
    if not p.is_file():raise ValueError("Grupa może zmieniać tylko istniejące pliki.")
    if p.stat().st_size>80_000:raise ValueError("Plik zbyt duży.")
    raw=p.read_bytes()
    if len(raw)>80_000:raise ValueError("Plik zbyt duży.")
    try:text=raw.decode("utf-8")
    except UnicodeError:raise ValueError("Plik nie jest UTF-8.")
    return {"path":rel,"original":raw,"old":sha(raw),"text":text,"mode":stat.S_IMODE(p.stat().st_mode)}

def unique_paths(workspace, paths):
    if not isinstance(paths,(list,tuple)) or not 2<=len(paths)<=3:raise ValueError("Wybierz 2–3 istniejące pliki.")
    resolved=set();inodes=set()
    for rel in paths:
        p=workspace.path(rel)
        if not p.is_file():raise ValueError("Grupa może zmieniać tylko istniejące pliki.")
        key=os.path.normcase(str(p.resolve()))
        st=p.stat();inode=(st.st_dev,st.st_ino)
        if key in resolved or (st.st_ino and inode in inodes):raise ValueError("Powtórzona ścieżka w grupie.")
        resolved.add(key);inodes.add(inode)

def prepare_temp(path, raw, mode):
    fd,name=tempfile.mkstemp(prefix=".local-agent-tmp-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as file:
            file.write(raw);file.flush();os.fsync(file.fileno())
        os.chmod(name,mode)
        return Path(name)
    except BaseException:
        try:os.unlink(name)
        except OSError:pass
        raise

def verify(workspace,row):
    p=workspace.path(row["path"])
    if not p.is_file() or p.stat().st_size!=len(row["original"]) or sha(p.read_bytes())!=row["old"]:
        raise ValueError("Konflikt: "+row["path"]+" zmienił się po odczycie.")
    return p

def commit_group(workspace, rows, final_check=None, post_check=None):
    unique_paths(workspace,[r["path"] for r in rows])
    staged=[];applied=[];keep=set()
    try:
        # All original bytes and backups verified before the first replacement.
        for r in rows:
            p=verify(workspace,r)
            backup=prepare_temp(p,r["original"],r["mode"])
            try:nextfile=prepare_temp(p,r["next"],r["mode"])
            except BaseException:
                backup.unlink(missing_ok=True);raise
            staged.append((r,p,backup,nextfile))
        for r,p,backup,nextfile in staged:verify(workspace,r)
        if final_check is not None:final_check()
        for r,p,backup,nextfile in staged:
            if verify(workspace,r)!=p:raise ValueError("Ścieżka projektu zmieniła się.")
            os.replace(nextfile,p)
            applied.append((r,p,backup))
        if final_check is not None:
            for r,p,backup in applied:
                if p.read_bytes()!=r["next"]:raise ValueError("Nie potwierdziłem wszystkich zapisanych plików grupy.")
        if post_check is not None:post_check()
    except BaseException as e:
        errors=[]
        for r,p,backup in reversed(applied):
            try:
                # Detect another writer before rolling back our own change.
                if workspace.path(r["path"])!=p or not p.is_file() or sha(p.read_bytes())!=sha(r["next"]):
                    raise ValueError("Plik został zmieniony zewnętrznie.")
                os.replace(backup,p)
            except Exception:
                keep.add(backup);errors.append(str(backup))
        if errors:raise RuntimeError("Nie udało się całkowicie cofnąć grupy. Zachowano oryginały w plikach: "+", ".join(errors)) from e
        raise
    finally:
        for r,p,backup,nextfile in staged:
            for f in (backup,nextfile):
                if f not in keep:
                    try:f.unlink(missing_ok=True)
                    except OSError:pass

def group_key():return "g-"+secrets.token_hex(6)
