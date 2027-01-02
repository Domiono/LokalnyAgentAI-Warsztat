"""Future separately authorized exact artifact accounting helper, not a downloader."""
import ctypes, hashlib, os, stat
from pathlib import Path
C=ctypes.CDLL(None,use_errno=True)
C.mmap.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_long]
C.mmap.restype=ctypes.c_void_p
C.mincore.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p]
C.mincore.restype=ctypes.c_int
C.munmap.argtypes=[ctypes.c_void_p,ctypes.c_size_t]
C.munmap.restype=ctypes.c_int
def need(test,msg):
    if not test:raise RuntimeError(msg)
def resident(fd,size):
    n=(size+os.sysconf("SC_PAGE_SIZE")-1)//os.sysconf("SC_PAGE_SIZE")
    # PROT_READ, MAP_PRIVATE. No page faults, queries every page.
    ptr=C.mmap(None,size,1,2,fd,0)
    need(ptr!=ctypes.c_void_p(-1).value,"mmap failed")
    try:
        v=(ctypes.c_ubyte*n)()
        need(C.mincore(ptr,size,v)==0,"mincore unavailable")
        bitmap=bytes(i&1 for i in v)
        return {"pages":n,"resident":sum(bitmap),"bitmap_sha":hashlib.sha256(bitmap).hexdigest()}
    finally:need(C.munmap(ptr,size)==0,"munmap failed")
def verify_and_cold(path,expected_size,expected_sha):
    # Caller must ensure owned private directory, no other reader, exact file.
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        st=os.fstat(fd)
        need(stat.S_ISREG(st.st_mode) and st.st_uid==os.getuid() and st.st_nlink==1 and st.st_size==expected_size and not (st.st_mode&0o222),"not exact owned immutable single-link artifact")
        with os.fdopen(os.dup(fd),"rb") as f: need(hashlib.file_digest(f,"sha256").hexdigest()==expected_sha,"SHA mismatch")
        warm=resident(fd,st.st_size)
        need(warm["resident"]>0,"mincore failed warm positive control")
        os.posix_fadvise(fd,0,st.st_size,os.POSIX_FADV_DONTNEED)
        cold=resident(fd,st.st_size)
        need(cold["resident"]==0,"some pages still resident")
        last=os.fstat(fd);lst=os.stat(path,follow_symlinks=False)
        ident=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
        need(ident(st)==ident(last)==ident(lst),"file changed")
        return {"size":st.st_size,"sha":expected_sha,"warm":warm,"cold":cold}
    finally:os.close(fd)
