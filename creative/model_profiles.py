"""Known official model downloads and conservative startup memory estimates."""
from dataclasses import dataclass

@dataclass(frozen=True)
class ModelProfile:
    label: str
    filename: str
    url: str
    size: int
    sha: str

PROFILES = {
    "3": ModelProfile("Qwen Coder 3B", "qwen-coder-3b.gguf",
        "https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct-GGUF/resolve/main/qwen2.5-coder-3b-instruct-q4_k_m.gguf",
        2104932800, "724fb256bec1ff062b2f65e4569e871ad2e95ab2a3989723d1769c54294730b7"),
    "7": ModelProfile("Qwen Coder 7B", "qwen-coder-7b.gguf",
        "https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF/resolve/main/qwen2.5-coder-7b-instruct-q4_k_m.gguf",
        4683073536, "509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c"),
}

def estimated_ram(size: int) -> int:
    """Conservative advisory, not a guarantee of inference memory."""
    return size + 1536 * 1024**2

def available_windows_ram():
    import os
    if os.name != "nt":
        return None
    import ctypes
    from ctypes import wintypes
    class Status(ctypes.Structure):
        _fields_ = [("length", wintypes.DWORD), ("load", wintypes.DWORD)] + [
            (n, ctypes.c_ulonglong) for n in ("total_phys", "avail_phys", "total_page", "avail_page", "total_virtual", "avail_virtual", "extended_virtual")]
    status = Status()
    status.length = ctypes.sizeof(status)
    if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        return int(status.avail_phys)
    return None
