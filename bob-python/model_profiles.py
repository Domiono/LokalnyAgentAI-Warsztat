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
    "3": ModelProfile("Qwen Coder 3B (tylko badania/testy)", "qwen-coder-3b.gguf",
        "https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct-GGUF/resolve/main/qwen2.5-coder-3b-instruct-q4_k_m.gguf",
        2104932800, "724fb256bec1ff062b2f65e4569e871ad2e95ab2a3989723d1769c54294730b7"),
    "4": ModelProfile("Qwen3 4B (podgląd rozmowy, Apache 2.0)", "qwen3-4b-chat.gguf",
        "https://huggingface.co/Qwen/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf",
        2497280256, "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5"),
    "code4": ModelProfile("Qwen3 4B (programowanie, testowy)", "qwen3-4b-code.gguf",
        "https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/resolve/main/Qwen3-4B-Instruct-2507-Q4_K_M.gguf",
        2497281120, "3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597"),
    "7": ModelProfile("Qwen Coder 7B", "qwen-coder-7b.gguf",
        "https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF/resolve/main/qwen2.5-coder-7b-instruct-q4_k_m.gguf",
        4683073536, "509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c"),
    "bielik15": ModelProfile("Bielik 1,5B (polska rozmowa, Apache 2.0)", "bielik-15b-chat.gguf",
        "https://huggingface.co/speakleash/Bielik-1.5B-v3.0-Instruct-GGUF/resolve/d3f43577b7b23c3e8a9671e1b35d26d74736277f/Bielik-1.5B-v3.0-Instruct.Q8_0.gguf",
        1699568288, "014fc8a22eb85c557e395476071bacd14dd8c8a69dedb96e5dd17e8bb7cee9c3"),
    "bielik45": ModelProfile("Bielik 4,5B (polska rozmowa, Apache 2.0)", "bielik-45b-chat.gguf",
        "https://huggingface.co/speakleash/Bielik-4.5B-v3.0-Instruct-GGUF/resolve/f9b3ef0abcc8c37136800c6c66b46d8d9ea60830/Bielik-4.5B-v3.0-Instruct.Q8_0.gguf",
        5061215424, "77eafc61197b394566939c7963c66861bb284eec6b183c56f5e531116b724aa6"),
    "bielik45q4": ModelProfile("Bielik 4,5B Q4 (konwersja Second State, Apache 2.0)", "bielik-45b-q4-chat.gguf",
        "https://huggingface.co/gaianet/Bielik-4.5B-v3.0-Instruct-GGUF/resolve/8a83f6c57d59b7fc1407eaa66e2f43186aa1a0fc/Bielik-4.5B-v3.0-Instruct-Q4_K_M.gguf",
        2878886912, "39fb78db7c5e1582d3ef5bded109cd98606aabd5acbb5c98601155174b6763e1"),
}

def estimated_ram(size: int) -> int:
    """Conservative advisory, not a guarantee of inference memory."""
    return max(size + 1536 * 1024**2, int(5.4 * 1024**3) if size in (PROFILES["4"].size,PROFILES["bielik45q4"].size) else int(8.2 * 1024**3) if size == PROFILES["7"].size else int(6.2 * 1024**3) if size == PROFILES["code4"].size else 0)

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

def preview_mode():
    import os
    return os.environ.get("LOCAL_AGENT_MODEL_MODE") in ("qwen3_chat_preview", "bielik_chat_preview")

def qwen3_preview_mode():
    import os
    return os.environ.get("LOCAL_AGENT_MODEL_MODE") == "qwen3_chat_preview"

def request_for_model(url, payload):
    """The evaluated 4B profile is conversation-only; JSON is not authority."""
    from urllib.parse import urlsplit
    target = urlsplit(url)
    if not preview_mode() or payload is None or target.hostname != "127.0.0.1" or target.path != "/v1/chat/completions":
        return payload
    if "response_format" in payload or "tools" in payload or "tool_choice" in payload:
        raise ValueError("Wybrany profil jest na razie trybem testowym rozmowy. Do pracy modelowej wybierz przetestowany profil.")
    return {**payload, "chat_template_kwargs": {"enable_thinking": False}} if qwen3_preview_mode() else payload
