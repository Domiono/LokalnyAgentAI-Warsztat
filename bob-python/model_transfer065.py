"""Resumable, SHA-pinned model downloads. Only an exact complete file is publishable."""
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import re
import urllib.request

CHUNK=1024**2
RESERVE=256*CHUNK

def partial_path(target):
    return Path(target).with_suffix(".part")

def existing_prefix(target,size):
    part=partial_path(target)
    if part.is_symlink():raise ValueError("Nie używam dowiązania jako pliku częściowego modelu.")
    if not part.exists():return 0
    if not part.is_file() or part.stat().st_size>size:
        raise ValueError("Nieprawidłowy plik częściowy modelu. Nie zmieniono go.")
    return part.stat().st_size

def remaining_bytes(target,size):
    return size-existing_prefix(target,size)+RESERVE

@contextmanager
def _lock(target):
    # The lock file stays; OS advisory lock releases even if setup crashes.
    lock=Path(str(partial_path(target))+".lock")
    if lock.is_symlink():raise ValueError("Nieprawidłowa blokada pobierania.")
    with lock.open("a+b") as f:
        if os.name=="nt":
            import msvcrt
            f.seek(0)
            try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            except OSError as exc:raise OSError("Trwa inne pobieranie tego modelu.") from exc
            try:yield
            finally:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
        else:
            import fcntl
            try:fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
            except OSError as exc:raise OSError("Trwa inne pobieranie tego modelu.") from exc
            try:yield
            finally:fcntl.flock(f.fileno(),fcntl.LOCK_UN)

def _header(response,name):
    headers=getattr(response,"headers",None)
    return headers.get(name) if headers is not None else None

def _status(response):
    return getattr(response,"status",None) or response.getcode()

def _length(response,expected):
    value=_header(response,"Content-Length")
    if value is not None and (not re.fullmatch(r"[0-9]+",value) or int(value)!=expected):
        raise ValueError("Nie potwierdzono rozmiaru odpowiedzi pobierania. Częściowy plik pozostał na dysku.")
    encoding=_header(response,"Content-Encoding")
    if encoding and encoding.lower()!="identity":
        raise ValueError("Nieoczekiwane kodowanie modelu. Częściowy plik zachowany.")

def _publish(part,target,size,sha):
    # Re-read complete bytes from disk; never trust a streamed or cached hash.
    h=hashlib.sha256();read=0
    with part.open("rb") as f:
        magic=f.read(4);h.update(magic);read+=len(magic)
        for chunk in iter(lambda:f.read(CHUNK),b""):
            read+=len(chunk);h.update(chunk)
            if read>size:break
    if magic!=b"GGUF" or read!=size or part.stat().st_size!=size or h.hexdigest()!=sha:
        part.unlink()
        raise ValueError("Nieprawidłowy GGUF, rozmiar lub suma SHA-256; odrzucono niekompletny plik.")
    if os.name=="nt":
        # Windows rename is no-replace (unlike POSIX rename).
        os.rename(part,target)
    else:
        # Atomic no-overwrite publication within same directory.
        os.link(part,target)
        part.unlink()

def download(target,profile,open_url=None,progress=None):
    target=Path(target);part=partial_path(target)
    if target.exists() or target.is_symlink():raise FileExistsError("Model już istnieje. Nie nadpisano pliku.")
    target.parent.mkdir(parents=True,exist_ok=True)
    open_url=open_url or urllib.request.urlopen
    with _lock(target):
        if target.exists() or target.is_symlink():raise FileExistsError("Model już istnieje. Nie nadpisano pliku.")
        total=existing_prefix(target,profile.size)
        if total==profile.size:
            _publish(part,target,profile.size,profile.sha)
            return
        headers={"User-Agent":"LocalAgentSetup/0.65","Accept-Encoding":"identity"}
        if total:headers["Range"]=f"bytes={total}-"
        req=urllib.request.Request(profile.url,headers=headers)
        with open_url(req,timeout=60) as response:
            status=_status(response)
            if status==206:
                expected=f"bytes {total}-{profile.size-1}/{profile.size}"
                if not total or _header(response,"Content-Range")!=expected:
                    raise ValueError("Nie potwierdzono zakresu wznawiania. Częściowy plik zachowany.")
                mode="ab"
            elif status==200:
                # A server ignoring Range supplied the full file, not suffix.
                total=0;mode="wb"
            else:raise ValueError("Nieprawidłowy status pobierania modelu.")
            _length(response,profile.size-total)
            with part.open(mode) as f:
                while True:
                    block=response.read(CHUNK)
                    if not block:break
                    if total+len(block)>profile.size:
                        f.close();part.unlink()
                        raise ValueError("Pobrano zbyt duży plik.")
                    f.write(block);total+=len(block)
                    if progress:progress(total,profile.size)
        if total!=profile.size:
            # Safe retry: explicit consent in setup; use Range only then.
            raise OSError(f"Pobieranie przerwane ({total} z {profile.size} B). Częściowy plik zachowany do wznowienia.")
        _publish(part,target,profile.size,profile.sha)
