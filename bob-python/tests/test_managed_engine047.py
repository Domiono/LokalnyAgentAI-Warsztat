import os,tempfile,unittest,subprocess
from pathlib import Path
from unittest.mock import patch
from managed_engine import ManagedEngine
class Proc:
 def __init__(self):self.stopped=False
 def poll(self):return 0 if self.stopped else None
 def terminate(self):self.stopped=True
 def wait(self,timeout=None):return 0
 def kill(self):self.stopped=True
class TestManagedEngine(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
  for n in ("llama-server.exe","bielik-15b-chat.gguf","qwen-coder-7b.gguf"):(self.root/n).write_bytes(b"fixture")
  self.spawned=[];self.free=9*1024**3;self.fail_spawn=False
  self.old=dict(os.environ)
  def spawn(cmd,**kwargs):
   if self.spawned:self.assertTrue(self.spawned[-1][1].stopped)
   if self.fail_spawn and "qwen-coder-7b.gguf" in cmd[2]:raise OSError("QA engine error")
   p=Proc();self.spawned.append((cmd,p));return p
  self.m=ManagedEngine(self.root/"llama-server.exe",self.root/"bielik-15b-chat.gguf",ram=lambda:self.free,spawn=spawn,health=lambda p,k:True,client=lambda p:object(),logdir=self.root)
  # Private test fixture: skip multi-gigabyte hash only, never production.
  self.m._verify_coder=lambda checkpoint=lambda:None:self.root/"qwen-coder-7b.gguf"
 def tearDown(self):
  self.m.stop();os.environ.clear();os.environ.update(self.old);self.tmp.cleanup()
 def test_success_and_restore(self):
  self.m.ensure();key=os.environ["LOCAL_AGENT_API_KEY"]
  with self.m.coding():
   self.assertEqual(self.m.active.name,"qwen-coder-7b.gguf");self.assertNotIn("LOCAL_AGENT_MODEL_MODE",os.environ)
   self.assertNotEqual(key,os.environ["LOCAL_AGENT_API_KEY"])
  self.assertIsNone(self.m.active);self.assertIsNone(self.m.proc)
  self.assertEqual(os.environ["LOCAL_AGENT_MODEL_MODE"],"bielik_chat_preview")
  self.assertEqual(len(self.spawned),2)
  self.assertTrue(self.spawned[-1][1].stopped)
  self.assertNotIn("LOCAL_AGENT_API_KEY",os.environ)
  self.m.ensure()
  self.assertEqual(self.m.active,self.m.preferred)
  self.assertEqual(len(self.spawned),3)
 def test_low_ram_or_failed_start_restores_preferred_marker(self):
  self.m.ensure();self.free=0
  with self.assertRaises(ValueError):
   with self.m.coding():self.fail("Unexpected coding")
  self.assertEqual(os.environ["LOCAL_AGENT_MODEL_MODE"],"bielik_chat_preview")
  self.assertIsNone(self.m.active);self.assertTrue(self.m.warning)
  self.free=9*1024**3;self.m.ensure();self.fail_spawn=True
  with self.assertRaises(OSError):
   with self.m.coding():pass
  self.assertIsNone(self.m.active);self.assertIsNone(self.m.proc)
  self.m.ensure();self.assertEqual(self.m.active,self.m.preferred)
 def test_missing_coder_keeps_conversation_running(self):
  self.m.ensure()
  self.m._verify_coder=lambda checkpoint=lambda:None:(_ for _ in ()).throw(ValueError("missing"))
  with self.assertRaises(ValueError):
   with self.m.coding():pass
  self.assertEqual(self.m.active,self.m.preferred);self.assertEqual(len(self.spawned),1)
 def test_user_exception_releases_coder(self):
  self.m.ensure()
  with self.assertRaises(RuntimeError):
   with self.m.coding():raise RuntimeError("QA error")
  self.assertIsNone(self.m.active);self.assertIsNone(self.m.proc);self.assertTrue(self.spawned[-1][1].stopped)
  self.m.ensure();self.assertEqual(self.m.active,self.m.preferred)
if __name__=="__main__":unittest.main()
