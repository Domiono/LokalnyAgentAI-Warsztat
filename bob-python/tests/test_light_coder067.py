"""Temporary, already-installed exact 3B fallback; real child lifecycle with synthetic files."""
import os,sys,tempfile,hashlib,subprocess,unittest
from pathlib import Path
from unittest.mock import patch
from managed_engine import ManagedEngine
from model_profiles import PROFILES,ModelProfile
class Lightweight(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.env=patch.dict(os.environ);self.env.start()
  self.exe=self.root/"test-cpu";self.exe.write_bytes(b"fixture")
  self.chat=self.root/PROFILES["bielik15"].filename;self.chat.write_bytes(b"bielik")
  self.free=5*1024**3;self.procs=[];self.cmds=[]
  self.data={"3":b"light","code4":b"stronger"}
  profiles={}
  for k,raw in self.data.items():
   p=PROFILES[k];profiles[k]=ModelProfile(p.label,p.filename,p.url,len(raw),hashlib.sha256(raw).hexdigest())
  self.patch=patch.dict(PROFILES,profiles);self.patch.start()
  def spawn(cmd,**kwargs):
   self.assertTrue(all(p.poll() is not None for p in self.procs))
   p=subprocess.Popen([sys.executable,"-c","import time;time.sleep(60)"],**kwargs)
   self.procs.append(p);self.cmds.append(cmd);return p
  self.m=ManagedEngine(self.exe,self.chat,ram=lambda:self.free,spawn=spawn,health=lambda p,k:True,client=lambda p:object(),logdir=self.root)
 def tearDown(self):
  self.m.stop();self.assertTrue(all(p.poll() is not None for p in self.procs))
  self.patch.stop();self.env.stop();self.tmp.cleanup()
 def install(self,k):
  p=self.root/PROFILES[k].filename;p.write_bytes(self.data[k]);return p
 def test_5gib_uses_preinstalled_3b_and_restores_exact_profile(self):
  light=self.install("3");self.m.ensure();self.assertTrue(self.m.active.samefile(self.chat))
  with self.m.coding():
   self.assertTrue(self.m.active.samefile(light))
   cmd=self.cmds[-1];self.assertEqual(cmd[cmd.index("-c")+1],"3072");self.assertEqual(cmd[cmd.index("-b")+1],"128")
   self.assertEqual(cmd[cmd.index("-ub")+1],"128")
   self.assertNotIn("LOCAL_AGENT_MODEL_MODE",os.environ)
  self.assertIsNone(self.m.proc);self.assertEqual(os.environ["LOCAL_AGENT_MODEL_MODE"],"bielik_chat_preview")
  self.m.ensure();self.assertTrue(self.m.active.samefile(self.chat));self.assertEqual(light.read_bytes(),self.data["3"])
 def test_stronger_first_when_fit_and_3b_only_after_real_release_ram_check(self):
  stronger=self.install("code4");light=self.install("3")
  self.m.ensure()
  with self.m.coding():self.assertTrue(self.m.active.samefile(light))
  self.free=9*1024**3
  self.m.ensure()
  with self.m.coding():self.assertTrue(self.m.active.samefile(stronger))
 def test_too_little_ram_and_corrupt_file_hold_no_extra_engine(self):
  light=self.install("3");self.m.ensure();before=len(self.procs)
  light.write_bytes(b"WRONG")
  with self.assertRaisesRegex(ValueError,"SHA-256"):
   with self.m.coding():self.fail("wrong hash")
  self.assertTrue(self.m.active.samefile(self.chat));self.assertEqual(len(self.procs),before)
  light.write_bytes(self.data["3"]);self.free=4*1024**3-1
  with self.assertRaisesRegex(ValueError,"4 GiB"):
   with self.m.coding():self.fail("insufficient free")
  self.assertIsNone(self.m.proc);self.assertEqual(len(self.procs),before)
  self.assertTrue(self.m.preferred.samefile(self.chat));self.assertEqual(os.environ["LOCAL_AGENT_MODEL_MODE"],"bielik_chat_preview")
 def test_missing_installed_models_does_not_stop_existing_chat(self):
  self.m.ensure()
  with self.assertRaisesRegex(ValueError,"Brakuje zainstalowanego"):
   with self.m.coding():self.fail("not installed")
  self.assertTrue(self.m.active.samefile(self.chat));self.assertEqual(len(self.procs),1)
if __name__=="__main__":unittest.main()
