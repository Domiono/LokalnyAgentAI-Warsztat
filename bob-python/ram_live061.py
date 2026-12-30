"""Actual local process resident memory, distinct from disk/estimated model RAM."""
import os,re
from model_profiles import available_windows_ram
from natural_chat import fold
GIB=1024**3;MIB=1024**2
def requested(text):
    t=" ".join(fold(text).split()).rstrip(" .!?")
    t=re.sub(r"^(?:bob,? |prosze )+","",t)
    return t in ("ile ram zuzywa bob","ile ram zuzywasz","ile teraz zajmujesz ram","ile pamieci ram zuzywa bob","sprawdz zuzycie ram boba","pokaz zuzycie ram boba","ile ram teraz zuzywa bob")
def working_set(pid=None):
    if os.name!="nt":
        # Linux development host only; never pretend this represents Windows or Android.
        if pid is not None:return None
        try:
            from pathlib import Path
            pages=int(Path("/proc/self/statm").read_text().split()[1]);return pages*os.sysconf("SC_PAGE_SIZE")
        except (OSError,ValueError,IndexError):return None
    import ctypes
    from ctypes import wintypes
    class Counters(ctypes.Structure):
        _fields_=[("cb",wintypes.DWORD),("faults",wintypes.DWORD)]+[(s,ctypes.c_size_t) for s in ("peak_ws","ws","quota_peak_paged","quota_paged","quota_peak_nonpaged","quota_nonpaged","pagefile","peak_pagefile")]
    k=ctypes.WinDLL("kernel32",use_last_error=True);ps=ctypes.WinDLL("psapi",use_last_error=True)
    k.GetCurrentProcess.restype=wintypes.HANDLE
    k.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];k.OpenProcess.restype=wintypes.HANDLE
    k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL
    ps.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD];ps.GetProcessMemoryInfo.restype=wintypes.BOOL
    handle=k.GetCurrentProcess() if pid is None else k.OpenProcess(0x1000|0x0010,False,pid)
    if not handle:return None
    try:
        info=Counters();info.cb=ctypes.sizeof(info)
        return int(info.ws) if ps.GetProcessMemoryInfo(handle,ctypes.byref(info),info.cb) and info.ws>0 else None
    finally:
        if pid is not None:k.CloseHandle(handle)
def handle(model):
    from managed_engine import ManagedEngine
    try:own=working_set()
    except (OSError,ValueError):own=None
    try:free=available_windows_ram()
    except (OSError,ValueError):free=None
    platform="Windows" if os.name=="nt" else "Linux (środowisko testowe)"
    rows=[f"Rzeczywisty odczyt RAM · {platform}.",f"Proces aplikacji Bob (pamięć rezydentna): {own/MIB:.1f} MiB." if own is not None else "Proces aplikacji Bob: odczyt niedostępny."]
    if isinstance(model,ManagedEngine):
        p=model.proc
        if p is not None and p.poll() is None:
            try:memory=working_set(p.pid)
            except (OSError,ValueError,AttributeError):memory=None
            if model.proc is not p or p.poll() is not None:memory=None
            rows.append(f"Własny proces silnika modelu (pamięć rezydentna): {memory/MIB:.1f} MiB." if memory is not None else "Własny proces silnika działa, ale odczyt pamięci jest niedostępny.")
        else:rows.append("Własny proces modelu: nieuruchomiony.")
    elif model is not None and getattr(model,"text_available",True):rows.append("Zewnętrzny silnik modelu: nie mierzę procesu spoza Boba.")
    else:rows.append("Własny proces modelu: nieuruchomiony.")
    rows.append(f"RAM dostępny według systemu: {free/GIB:.2f} GiB." if free is not None else "RAM dostępny według systemu: odczyt niedostępny.")
    rows.append("Pamięć rezydentna nie jest rozmiarem pliku GGUF. Nie sumuję procesów, ponieważ mogą współdzielić pamięć; nie obejmuje przeglądarki ani GPU. Niczego nie uruchamiam ani nie zatrzymuję.")
    return "\n".join(rows)
