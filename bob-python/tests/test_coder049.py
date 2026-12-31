import os,tempfile,hashlib,unittest
from pathlib import Path
from unittest.mock import patch
from managed_engine import ManagedEngine
from model_profiles import PROFILES,ModelProfile,estimated_ram
class Proc:
 def __init__(self):self.stopped=False
 def poll(self):return 0 if self.stopped else None
 def terminate(self):self.stopped=True
 def wait(self,timeout=None):return 0
 def kill(self):self.stopped=True
class TestCompactCoder(unittest.TestCase):
 def test_profile(self):
  p=PROFILES["code4"];self.assertEqual(p.size,2497281120);self.assertEqual(p.sha,"3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597");self.assertGreater(estimated_ram(p.size),6*1024**3);self.assertLess(estimated_ram(p.size),estimated_ram(PROFILES["7"].size))
 def test_hash_and_single_engine(self):
  old=dict(os.environ)
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/"llama-server.exe").write_bytes(b"fixture");chat=root/PROFILES["bielik15"].filename;chat.write_bytes(b"bielik")
   profile=PROFILES["code4"];code=root/profile.filename;code.write_bytes(b"test4")
   proc=[];cmds=[]
   def spawn(cmd,**kwargs):
    if proc:self.assertTrue(proc[-1].stopped)
    p=Proc();proc.append(p);cmds.append(cmd);return p
   m=ManagedEngine(root/"llama-server.exe",chat,ram=lambda:9*1024**3,spawn=spawn,health=lambda p,k:True,client=lambda p:object(),logdir=root)
   fake=ModelProfile(profile.label,profile.filename,profile.url,5,hashlib.sha256(b"test4").hexdigest())
   try:
    with patch.dict(PROFILES,{"code4":fake}):
     m.ensure()
     with m.coding():
      self.assertEqual(m.active,code.resolve());self.assertIn("--reasoning",cmds[-1]);self.assertIn("3072",cmds[-1]);self.assertNotIn("LOCAL_AGENT_MODEL_MODE",os.environ)
     self.assertIsNone(m.active);self.assertIsNone(m.proc)
     m.ensure();self.assertEqual(m.active,chat.resolve())
     code.write_bytes(b"wrong");self.assertRaises(ValueError,m._verify_coder);self.assertEqual(m.active,chat.resolve())
   finally:m.stop();os.environ.clear();os.environ.update(old)
