"""Experimental explicit Windows read-only handle snapshot, pending real Win QA.
No model/tool route. Hold selected root and parent directories without delete share,
reject reparse points, require final handle path inside exact root, deny file write
and deletion share during bounded read. No fallback to ordinary open.
"""
import ctypes, hashlib, os
from pathlib import Path
from program_adapters import clean_part
class Hold(ValueError): pass
def permitted(root,relative,limit=4*1024*1024,checkpoint=lambda _:None,expected_root=None):
    if os.name!='nt':raise Hold('wymaga Windows')
    from ctypes import wintypes as W
    if type(relative) is not str or len(relative)>200 or ':' in relative or '\\' in relative:
        raise Hold('niedozwolony zakres')
    parts=relative.split('/')
    if not 1<=len(parts)<=8 or not all(clean_part(p) for p in parts) or any(p.rstrip(' .')!=p for p in parts):raise Hold('niedozwolony zakres')
    if type(limit) is not int or not 1<=limit<=4*1024*1024:raise Hold('limit')
    class Info(ctypes.Structure):
        _fields_=[('attributes',W.DWORD),('creation',W.FILETIME),('access',W.FILETIME),('write',W.FILETIME),('volume',W.DWORD),('size_hi',W.DWORD),('size_lo',W.DWORD),('links',W.DWORD),('index_hi',W.DWORD),('index_lo',W.DWORD)]
    k=ctypes.WinDLL('kernel32',use_last_error=True)
    k.CreateFileW.argtypes=[W.LPCWSTR,W.DWORD,W.DWORD,ctypes.c_void_p,W.DWORD,W.DWORD,W.HANDLE];k.CreateFileW.restype=W.HANDLE
    k.GetFileInformationByHandle.argtypes=[W.HANDLE,ctypes.POINTER(Info)];k.GetFileInformationByHandle.restype=W.BOOL
    k.GetFinalPathNameByHandleW.argtypes=[W.HANDLE,W.LPWSTR,W.DWORD,W.DWORD];k.GetFinalPathNameByHandleW.restype=W.DWORD
    k.GetFileType.argtypes=[W.HANDLE];k.GetFileType.restype=W.DWORD
    k.ReadFile.argtypes=[W.HANDLE,ctypes.c_void_p,W.DWORD,ctypes.POINTER(W.DWORD),ctypes.c_void_p];k.ReadFile.restype=W.BOOL
    k.CloseHandle.argtypes=[W.HANDLE];k.CloseHandle.restype=W.BOOL
    k.GetDriveTypeW.argtypes=[W.LPCWSTR];k.GetDriveTypeW.restype=W.UINT
    k.GetVolumeInformationByHandleW.argtypes=[W.HANDLE,W.LPWSTR,W.DWORD,ctypes.POINTER(W.DWORD),ctypes.POINTER(W.DWORD),ctypes.POINTER(W.DWORD),W.LPWSTR,W.DWORD];k.GetVolumeInformationByHandleW.restype=W.BOOL
    INVALID=ctypes.c_void_p(-1).value
    DIR=0x10;REPARSE=0x400;OPEN_EXISTING=3
    # BACKUP_SEMANTICS for directories, OPEN_REPARSE_POINT for the last
    # component and no delete sharing while all parent handles stay open.
    flags=0x02000000|0x00200000
    handles=[]
    def open_handle(path,directory):
        h=k.CreateFileW(str(path),0x81 if directory else 0x80000000,3 if directory else 1,None,OPEN_EXISTING,flags,None)
        if h in (None,INVALID):raise Hold('zatwierdzony plik niedostępny lub zmieniony')
        handles.append(h);return h
    def info(h):
        r=Info()
        if not k.GetFileInformationByHandle(h,ctypes.byref(r)):raise Hold('nie potwierdzono tożsamości')
        if r.attributes & REPARSE:raise Hold('niedozwolony reparse')
        return r
    def path_of(h):
        b=ctypes.create_unicode_buffer(32768)
        n=k.GetFinalPathNameByHandleW(h,b,len(b),0)
        if not n or n>=len(b):raise Hold('nie potwierdzono ścieżki')
        # Native namespace path, exact canonical final handle path.
        return os.path.normcase(os.path.normpath(b.value))
    def ident(x):return x.volume,x.index_hi,x.index_lo,x.attributes,x.size_hi,x.size_lo,x.links,x.write.dwHighDateTime,x.write.dwLowDateTime
    selected=Path(root)
    if not selected.is_absolute() or len(selected.drive)!=2 or k.GetDriveTypeW(selected.anchor)!=3:raise Hold('pilot tylko lokalny dysk NTFS')
    base=selected.resolve(strict=True)
    def selected_identity():
        st=base.stat(follow_symlinks=False);return (st.st_dev,st.st_ino)
    if expected_root is not None and (type(expected_root) is not tuple or len(expected_root)!=2 or not all(type(x) is int for x in expected_root) or base!=selected or selected_identity()!=expected_root):raise Hold('zmieniony zatwierdzony folder')
    if len(base.drive)!=2 or k.GetDriveTypeW(base.anchor)!=3:raise Hold('pilot tylko lokalny dysk NTFS')
    try:
        dh=open_handle(base,True);ri=info(dh)
        if not ri.attributes&DIR or k.GetFileType(dh)!=1:raise Hold('nieprawidłowy folder')
        fs=ctypes.create_unicode_buffer(32)
        if not k.GetVolumeInformationByHandleW(dh,None,0,None,None,None,fs,len(fs)) or fs.value.upper()!='NTFS':raise Hold('pilot tylko lokalny dysk NTFS')
        rootpath=path_of(dh)
        # Exact selected drive/UNC root name, not merely a prefix, verified
        # through Windows canonical namespace obtained from held handle.
        expected=os.path.normcase(os.path.normpath(str(base)))
        actual=rootpath
        if actual.startswith('\\\\?\\unc\\'):actual='\\\\'+actual[8:]
        elif actual.startswith('\\\\?\\'):actual=actual[4:]
        if actual!=expected:raise Hold('folder zmienił się')
        # The exact no-delete, non-reparse root handle is held. Confirm the
        # same host-selected identity before opening any child or source file.
        if expected_root is not None and selected_identity()!=expected_root:raise Hold('zmieniony zatwierdzony folder')
        checkpoint('root-opened')
        held=[(dh,rootpath)]
        p=base;current=rootpath
        for part in parts[:-1]:
            p=p/part;h=open_handle(p,True);x=info(h)
            if not x.attributes&DIR or k.GetFileType(h)!=1:raise Hold('nieprawidłowy folder')
            expected_child=os.path.normcase(os.path.normpath(os.path.join(current,part)))
            if path_of(h)!=expected_child:raise Hold('folder poza zakresem')
            held.append((h,expected_child));current=expected_child;checkpoint('directory-opened')
        fh=open_handle(p/parts[-1],False);before=info(fh)
        expected_file=os.path.normcase(os.path.normpath(os.path.join(current,parts[-1])))
        size=(before.size_hi<<32)|before.size_lo
        if before.attributes&DIR or k.GetFileType(fh)!=1 or before.links!=1 or size>limit or path_of(fh)!=expected_file:raise Hold('nieprawidłowy plik')
        checkpoint('file-opened')
        data=[];total=0
        while total<=limit:
            request=min(65536,limit+1-total);buf=ctypes.create_string_buffer(request);count=W.DWORD()
            if not k.ReadFile(fh,buf,request,ctypes.byref(count),None):raise Hold('nie potwierdzono odczytu')
            if not count.value:break
            total+=count.value;data.append(buf.raw[:count.value])
        checkpoint('file-read')
        after=info(fh)
        if total!=size or total>limit or ident(before)!=ident(after) or path_of(fh)!=expected_file or any(path_of(h)!=n for h,n in held):raise Hold('zmiana podczas odczytu')
        raw=b''.join(data);return raw,hashlib.sha256(raw).hexdigest()
    finally:
        for h in reversed(handles):k.CloseHandle(h)
