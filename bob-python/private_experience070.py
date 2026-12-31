"""HOLD app-private local experience storage. No UI/route, no fallback on non-Windows."""
import os,sys,sqlite3,secrets,hmac
from pathlib import Path
from workshop import WindowsCredential
from auth070 import Auth
from experience_state070 import SessionBank
from bank070 import BANK_KEY
MAX=49152
PILOT_PURPOSE=b'BobAI/read-pilot070/protected-key/1\0'
BANK_PURPOSE=b'BobAI/experience070/protected-key/1\0'

class Dpapi:
    @property
    def available(self):return sys.platform=='win32'
    def protect(self,raw):
        if not self.available:raise ValueError("Windows DPAPI required")
        return WindowsCredential._crypt(raw,True)
    def unprotect(self,raw):
        if not self.available:raise ValueError("Windows DPAPI required")
        return WindowsCredential._crypt(raw,False)

def _private_root():
    if sys.platform!='win32' or not os.environ.get('LOCALAPPDATA'):raise ValueError('Windows app storage unavailable')
    root=Path(os.environ['LOCALAPPDATA'])
    if not root.is_absolute():raise ValueError('local app root')
    return root/'LocalAgentAI'/'private-agent070'

def _open(root,name):
    root=root.absolute();file=root/name
    # Refuse symlink/junction aliases before creating any directory and recheck
    # afterward. This is path validation, not a native Windows ACL/TOCTOU proof.
    if root.resolve()!=root or file.resolve()!=file:raise ValueError("private storage link")
    root.mkdir(parents=True,exist_ok=True)
    if root.resolve()!=root or file.resolve()!=file:raise ValueError("private storage link")
    db=sqlite3.connect(file,timeout=2)
    try:
        db.execute('PRAGMA secure_delete=ON')
        db.execute('PRAGMA journal_mode=DELETE')
        db.execute('CREATE TABLE IF NOT EXISTS key_state(id INTEGER PRIMARY KEY CHECK(id=1), phase TEXT NOT NULL, envelope BLOB)')
        db.execute('CREATE TABLE IF NOT EXISTS chat_options(name TEXT PRIMARY KEY,value TEXT NOT NULL)')
        db.commit()
        return db
    except BaseException:db.close();raise

class ProtectedStore:
    """Feature gate off means no DB/key creation. Host serializes lifecycle.
    Test vault injection requires explicit separate classmethod; never OS fallback.
    """
    def __init__(self,*,enabled=False):
        self.db=None;self.vault=Dpapi();self.purpose=BANK_PURPOSE;self.epoch=0
        if enabled is True:self.db=_open(_private_root(),'experience.sqlite')
    @classmethod
    def _qa(cls,root,vault,*,purpose=BANK_PURPOSE):
        # Only synthetic test harness may use; do not wire to production.
        x=cls();x.db=_open(Path(root),'experience.sqlite' if purpose==BANK_PURPOSE else 'read-pilot.sqlite');x.vault=vault;x.purpose=purpose;return x
    def close(self):
        self.epoch+=1
        if self.db is not None:self.db.close();self.db=None
    def _row(self):
        if self.db is None:raise ValueError('disabled')
        r=self.db.execute('SELECT phase,envelope FROM key_state WHERE id=1').fetchone()
        return r or ('disabled',None)
    def _rows(self):return self.db.execute('SELECT COUNT(*) FROM chat_options').fetchone()[0]
    def _decode(self,blob):
        if not isinstance(blob,bytes) or not 1<=len(blob)<=8192:raise ValueError('protected envelope')
        plain=self.vault.unprotect(blob)
        if not isinstance(plain,bytes) or len(plain)!=len(self.purpose)+32 or not plain.startswith(self.purpose):raise ValueError('protected purpose')
        return plain[len(self.purpose):]
    def status(self):
        if self.db is None:return 'disabled'
        try:
            phase,blob=self._row()
            if phase=='disabled' and blob is None and not self._rows():return 'disabled'
            if phase!='enabled':return 'unavailable'
            self._decode(blob);return 'enabled'
        except (ValueError,OSError,sqlite3.Error,TypeError):return 'unavailable'
    def key(self):
        phase,blob=self._row()
        if phase!='enabled':raise ValueError('not enabled')
        return self._decode(blob)
    def opt_in(self,*,explicit=False,retained_scope=False):
        if explicit is not True or retained_scope is not False or self.db is None:return False
        # All Windows metadata and protected ciphertext commit atomically.
        try:
            self.db.execute('BEGIN IMMEDIATE')
            phase,blob=self._row()
            if phase=='enabled':
                self._decode(blob);self.db.rollback();return True
            if phase!='disabled' or blob is not None or self._rows():raise ValueError('existing/lost state')
            k=secrets.token_bytes(32);encrypted=self.vault.protect(self.purpose+k)
            if not isinstance(encrypted,bytes) or not 1<=len(encrypted)<=8192 or not hmac.compare_digest(self._decode(encrypted),k):raise ValueError('key proof')
            self.db.execute('INSERT INTO key_state(id,phase,envelope) VALUES(1,?,?) ON CONFLICT(id) DO UPDATE SET phase=excluded.phase,envelope=excluded.envelope',('enabled',encrypted))
            self.db.commit();self.epoch+=1;return True
        except (ValueError,OSError,sqlite3.Error,TypeError):self.db.rollback();return False
    def erase(self,*,explicit=False):
        """Device-method erasure only. Never erase read pilot/shared legacy data."""
        if explicit is not True or self.db is None or self.purpose!=BANK_PURPOSE:return False
        try:
            self.db.execute('BEGIN IMMEDIATE')
            self.db.execute('DELETE FROM chat_options WHERE name=?',(BANK_KEY,))
            if self._rows():raise ValueError('unexpected private table content')
            self.db.execute('INSERT INTO key_state(id,phase,envelope) VALUES(1,?,NULL) ON CONFLICT(id) DO UPDATE SET phase=excluded.phase,envelope=NULL',('disabled',))
            self.db.commit();self.epoch+=1
            return self.status()=='disabled'
        except (ValueError,OSError,sqlite3.Error,TypeError):self.db.rollback();return False
    def bank(self,chat,checkpoint_auth,*,current,context,clock):
        if self.purpose!=BANK_PURPOSE:raise ValueError('wrong bank')
        # Host-only call; key not returned outside bank object.
        k=self.key();epoch=self.epoch
        return _PrivateBank(chat,checkpoint_auth,k,current=current,context=context,clock=clock,storage=self,epoch=epoch)

class _PrivateBank(SessionBank):
    def __init__(self,*args,storage,epoch,**kwargs):
        super().__init__(*args,**kwargs)
        self.storage=storage;self.epoch=epoch;self.db=storage.db
        self._guard_key=self.auth.tag({'purpose':'private-storage-guard/1'})
    def _valid_device(self):
        if self.storage.epoch!=self.epoch or self.storage.db is not self.db or self.storage.status()!='enabled':raise ValueError('storage epoch')
        key=self.storage.key()
        if not hmac.compare_digest(Auth(key,self.auth._domain).tag({'purpose':'private-storage-guard/1'}),self._guard_key):raise ValueError('key changed')
    def _raw(self):
        self._valid_device();return super()._raw()
    def _save(self,old,obj):
        # Serialize lifetime check + exact CAS against erase/opt-in on another
        # connection. A stale still-live host key cannot resurrect erased rows.
        self.db.execute('BEGIN IMMEDIATE')
        try:
            self._valid_device();new=self.auth.seal(obj)
            if old is None:n=self.db.execute('INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)',(BANK_KEY,new)).rowcount
            else:n=self.db.execute('UPDATE chat_options SET value=? WHERE name=? AND value=?',(new,BANK_KEY,old)).rowcount
            if n!=1:raise ValueError('bank conflict')
            self.db.commit()
        except BaseException:self.db.rollback();raise
    def current_checkpoint(self,b):
        self._valid_device();return super().current_checkpoint(b)

class ReadPilotKeys:
    """Windows private DPAPI key, distinct from experience; no implicit regeneration."""
    def __init__(self,*,enabled=False):
        self.store=ProtectedStore()
        self.store.purpose=PILOT_PURPOSE
        if enabled is True:self.store.db=_open(_private_root(),'read-pilot.sqlite')
    def key(self,*,explicit_opt_in=False,retained_scope=True):
        if self.store.status()=='enabled':return self.store.key()
        if explicit_opt_in is True and retained_scope is False and self.store.opt_in(explicit=True,retained_scope=False):return self.store.key()
        raise ValueError('read pilot key unavailable')
    def close(self):self.store.close()
