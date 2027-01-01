"""Public starter workspace and Windows-only OS-bound credential storage."""
import ctypes, json, os, sys, urllib.request, urllib.error
from pathlib import Path
from github_control import NoRedirect, GitHubError, valid_repo

OWNER="Domiono"
REPO="LokalnyAgentAI-Warsztat"
KEY=OWNER+"/"+REPO
TOKEN_URL="https://github.com/settings/personal-access-tokens/new?name=LokalnyAgentAI&description=Warsztat+AI&target_name=Domiono&expires_in=90&contents=write&actions=write&pull_requests=write"

def is_workshop(owner,repo):
    return isinstance(owner,str) and isinstance(repo,str) and (owner+"/"+repo).casefold()==KEY.casefold()

def public_status():
    from turn_ceiling071 import require,Effect
    require(Effect.REMOTE)
    url="https://api.github.com/repos/"+KEY
    try:
        request=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json","User-Agent":"LocalAgent/0.10","X-GitHub-Api-Version":"2026-03-10"})
        with urllib.request.build_opener(NoRedirect()).open(request,timeout=12) as res:
            raw=res.read(100001)
        if len(raw)>100000:raise ValueError()
        data=json.loads(raw)
        if data.get("full_name","").casefold()!=KEY.casefold() or data.get("private") is not False:raise ValueError()
        return True
    except (OSError,ValueError,TypeError):
        return False

class WindowsCredential:
    """Encrypted with DPAPI current-user scope, never stored in project/chat.
    On other systems there is deliberately no plaintext fallback."""
    def __init__(self,path=None):
        self.path=Path(path) if path else Path(os.environ.get("LOCALAPPDATA",Path.home()))/"LocalAgentAI"/"github-workshop.dpapi"
    @property
    def available(self):return sys.platform=="win32"
    @staticmethod
    def _crypt(data,encrypt):
        from ctypes import wintypes
        class Blob(ctypes.Structure):
            _fields_=[("cbData",wintypes.DWORD),("pbData",ctypes.POINTER(ctypes.c_ubyte))]
        buf=(ctypes.c_ubyte*len(data)).from_buffer_copy(data)
        source=Blob(len(data),buf); out=Blob()
        crypt=ctypes.WinDLL("crypt32",use_last_error=True)
        kernel=ctypes.WinDLL("kernel32",use_last_error=True)
        kernel.LocalFree.argtypes=[ctypes.c_void_p];kernel.LocalFree.restype=ctypes.c_void_p
        f=crypt.CryptProtectData if encrypt else crypt.CryptUnprotectData
        f.argtypes=[ctypes.POINTER(Blob),ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,wintypes.DWORD,ctypes.POINTER(Blob)]
        f.restype=wintypes.BOOL
        if not f(ctypes.byref(source),None,None,None,None,1,ctypes.byref(out)):
            raise OSError("Nie udało się użyć magazynu Windows.")
        try:return ctypes.string_at(out.pbData,out.cbData)
        finally:kernel.LocalFree(out.pbData)
    def save(self,token):
        if not self.available:return False
        if not isinstance(token,str) or not token.startswith("github_pat_") or len(token)>300 or any(x.isspace() for x in token):raise ValueError("Nieprawidłowy klucz.")
        payload=json.dumps({"repo":KEY,"token":token}).encode()
        encrypted=self._crypt(payload,True)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        tmp=self.path.with_suffix(".tmp")
        tmp.write_bytes(encrypted);os.replace(tmp,self.path)
        return True
    def load(self):
        if not self.available or not self.path.is_file():return None
        try:
            if self.path.stat().st_size>8192:return None
            data=json.loads(self._crypt(self.path.read_bytes(),False))
            token=data.get("token")
            if data.get("repo")==KEY and isinstance(token,str) and token.startswith("github_pat_") and len(token)<=300 and not any(x.isspace() for x in token):return token
        except (OSError,ValueError,TypeError):pass
        return None
    def clear(self):
        if self.available:self.path.unlink(missing_ok=True)
