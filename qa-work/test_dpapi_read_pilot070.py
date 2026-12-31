"""Actual Windows DPAPI test with disposable local application folder.
No existing Bob data, credentials, or real user keys. Never output the key.
"""
import contextlib,hashlib,hmac,os,sqlite3,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from private_experience070 import ReadPilotKeys,ProtectedStore
PROBE=b"Bob QA synthetic key possession"
def digest(k):return hmac.new(k,PROBE,hashlib.sha256).hexdigest()
class NativeStorage(unittest.TestCase):
 def test_dpapi_protected_restart_and_lost_key(self):
  self.assertEqual(sys.platform,'win32')
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{'LOCALAPPDATA':str(Path(td).resolve())}):
   root=Path(td)/'LocalAgentAI'/'private-agent070'
   x=ReadPilotKeys(enabled=False);self.assertFalse(root.exists());x.close()
   x=ReadPilotKeys(enabled=True)
   try:
    with self.assertRaises(ValueError):x.key()
    k=x.key(explicit_opt_in=True,retained_scope=False)
    self.assertEqual(len(k),32)
    self.assertEqual(x.key(),k)
    self.assertNotIn(k,(root/'read-pilot.sqlite').read_bytes())
    # Proof in fresh OS process, current user DPAPI, no key printed.
    code="from private_experience070 import ReadPilotKeys;import hmac,hashlib; x=ReadPilotKeys(enabled=True); print(hmac.new(x.key(),b'Bob QA synthetic key possession',hashlib.sha256).hexdigest());x.close()"
    cp=subprocess.run([sys.executable,'-c',code],capture_output=True,text=True,timeout=20,check=True)
    self.assertEqual(cp.stdout.strip(),digest(k))
    bank=ProtectedStore(enabled=True)
    try:
     self.assertTrue(bank.opt_in(explicit=True,retained_scope=False))
     self.assertNotEqual(bank.key(),k)
     self.assertTrue(bank.erase(explicit=True))
     self.assertEqual(x.key(),k)
    finally:bank.close()
   finally:x.close()
   # Corrupt only synthetic DPAPI envelope, require hard hold not new key.
   with contextlib.closing(sqlite3.connect(root/'read-pilot.sqlite')) as db:
    db.execute("UPDATE key_state SET envelope=? WHERE id=1",(b'bad synthetic ciphertext',));db.commit()
   y=ReadPilotKeys(enabled=True)
   try:
    self.assertEqual(y.store.status(),'unavailable')
    for kwargs in ({},{'explicit_opt_in':True,'retained_scope':False}):
     with self.assertRaises(ValueError):y.key(**kwargs)
   finally:y.close()
if __name__=='__main__':unittest.main(verbosity=2)
