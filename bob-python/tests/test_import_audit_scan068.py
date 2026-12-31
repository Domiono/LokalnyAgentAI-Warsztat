"""Actual synthetic Windows/Linux project read with mutation and pressure."""
import tempfile,unittest,os
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,project_import_audit065 as a
from project_import_fixture065 import TASK,FILES
class Scan(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  for k,v in FILES.items():
   p=self.root/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v.encode())
  self.w=Workspace(self.root);self.m=Memory(":memory:");self.addCleanup(self.m.db.close);self.state=gui.State(self.w,self.m,gui.PhotoOnlyModel())
 def test_report_and_pressure(self):
  with patch("model_profiles.available_windows_ram",return_value=5*1024**3):
   answer=self.state.chat.send(TASK)["answer"];self.assertIn("braki w widocznym pakiecie: 3",answer)
  real=a.read_bytes;seen=[]
  def read(*args):seen.append(args[1]);return real(*args)
  with patch.object(a,"read_bytes",side_effect=read),patch("model_profiles.available_windows_ram",side_effect=[5*1024**3,5*1024**3,128*1024**2]):
   stopped=self.state.chat.send(TASK)["answer"]
  self.assertEqual(stopped,a.LOW);self.assertEqual(len(seen),1)
  for k,v in FILES.items():self.assertEqual((self.root/k).read_bytes(),v.encode())
 def test_mutation_with_same_size_mtime_not_cached(self):
  real=a.read_bytes;counts={}
  def changed(w,p):
   raw=real(w,p);counts[p]=counts.get(p,0)+1
   if p=="main.py" and counts[p]==1:
    f=self.root/p;before=f.stat();f.write_bytes(raw.replace(b"pkg",b"xyz",1));os.utime(f,ns=(before.st_atime_ns,before.st_mtime_ns))
   return raw
  with patch.object(a,"read_bytes",side_effect=changed):
   answer=self.state.chat.send(TASK)["answer"]
  self.assertEqual(answer,a.STALE)
 def test_renamed_during_final_recheck_held(self):
  real=a.read_bytes;counts={}
  def moved(w,p):
   raw=real(w,p);counts[p]=counts.get(p,0)+1
   if p=="main.py" and counts[p]==2:(self.root/p).rename(self.root/"different.py")
   return raw
  with patch.object(a,"read_bytes",side_effect=moved):
   answer=self.state.chat.send(TASK)["answer"]
  self.assertEqual(answer,a.STALE)
if __name__=="__main__":unittest.main()
