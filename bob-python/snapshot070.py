"""Experimental, bounded read of approved local project paths. POSIX only here.
Never model exposed. No write, no symlink following, no reading outside approved dir
even if a path component is swapped after validation. Windows/SAF need equivalent
native handle implementation, not a fallback to ordinary path reopening.
"""
import os, stat, hashlib
from pathlib import Path
from program_adapters import clean_part
class Hold(ValueError): pass
def identity(st):
    return st.st_dev,st.st_ino,st.st_mode,st.st_size,st.st_mtime_ns,st.st_ctime_ns
def permitted(root,relative,limit=4*1024*1024,checkpoint=lambda _:None,expected_root=None):
    if os.name!='posix' or not all(hasattr(os,n) for n in ('O_NOFOLLOW','O_DIRECTORY','O_NONBLOCK')):
        raise Hold('bezpieczny odczyt tego środowiska nie został potwierdzony')
    if type(relative) is not str or len(relative)>200 or ':' in relative or '\\' in relative:
        raise Hold('niedozwolony zakres')
    parts=relative.split('/')
    if not 1<=len(parts)<=8 or not all(clean_part(p) for p in parts):
        raise Hold('niedozwolony zakres')
    if type(limit) is not int or not 1<=limit<=4*1024*1024:raise Hold('limit')
    # selected root is trusted host path, canonical before opening; reject a
    # swapped root by checking device/inode from opened handle.
    selected=Path(root);base=selected.resolve(strict=True);root_before=base.stat()
    if expected_root is not None and (type(expected_root) is not tuple or len(expected_root)!=2 or not all(type(x) is int for x in expected_root) or base!=selected or (root_before.st_dev,root_before.st_ino)!=expected_root):raise Hold('zmieniony zatwierdzony folder')
    if not stat.S_ISDIR(root_before.st_mode):raise Hold('folder')
    dflags=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW
    fflags=os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK
    dirs=[]; fd=None
    try:
        rfd=os.open(base,dflags);dirs.append(rfd)
        opened=os.fstat(rfd);actual=(opened.st_dev,opened.st_ino)
        if actual!=(root_before.st_dev,root_before.st_ino) or (expected_root is not None and actual!=expected_root):raise Hold('zmieniony folder')
        checkpoint('root-opened')
        for part in parts[:-1]:
            dirs.append(os.open(part,dflags,dir_fd=dirs[-1]))
            checkpoint('directory-opened')
        fd=os.open(parts[-1],fflags,dir_fd=dirs[-1])
        before=os.fstat(fd)
        # no block device, pipe, socket, shared hardlink or directory
        if not stat.S_ISREG(before.st_mode) or before.st_nlink!=1 or before.st_size>limit:raise Hold('nieprawidłowy plik')
        checkpoint('file-opened')
        chunks=[]; total=0
        while total<=limit:
            data=os.read(fd,min(65536,limit+1-total))
            if not data:break
            total+=len(data);chunks.append(data)
        after=os.fstat(fd);raw=b''.join(chunks)
        if total>limit or total!=before.st_size or identity(before)!=identity(after):raise Hold('zmiana podczas odczytu')
        checkpoint('file-read')
        # Verify the original names still reference the *same* handles. Do
        # not read another file to 'verify' an earlier observation.
        root_now=base.stat(follow_symlinks=False)
        if (root_now.st_dev,root_now.st_ino)!=(root_before.st_dev,root_before.st_ino):raise Hold('folder zmieniony')
        for i,p in enumerate(parts[:-1]):
            s=os.stat(p,dir_fd=dirs[i],follow_symlinks=False); held=os.fstat(dirs[i+1])
            if not stat.S_ISDIR(s.st_mode) or (held.st_dev,held.st_ino)!=(s.st_dev,s.st_ino):raise Hold('folder zmieniony')
        named=os.stat(parts[-1],dir_fd=dirs[-1],follow_symlinks=False)
        if identity(named)!=identity(after) or identity(os.fstat(fd))!=identity(after):raise Hold('plik zmieniony')
        return raw,hashlib.sha256(raw).hexdigest()
    except OSError as exc:raise Hold('zatwierdzony plik niedostępny lub zmieniony') from exc
    finally:
        if fd is not None:os.close(fd)
        for d in reversed(dirs):os.close(d)
