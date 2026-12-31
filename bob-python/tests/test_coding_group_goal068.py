import os,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,project_group,coding_group_goal068 as g
from coding_group_fixture068 import *
class GroupGoal(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def unchanged(self,skip=()):
  for n,b in FILES.items():
   if n not in skip:self.assertEqual((self.root/n).read_bytes(),b,n)
 def proposal(self):
  a=self.send(GOAL);self.assertIn("przed 2/12, po 12/12",a);self.assertIn("Każda pojedyncza zmiana",a);self.assertEqual(len(self.state.w.groups),1);self.assertFalse(self.state.w.pending);self.unchanged();return next(iter(self.state.w.groups))
 def runtime(self):
  # Trusted synthetic fixture only; Bob never calls this or executes user code.
  code="from test_fee import test_fee;from test_average import test_average;from test_checkout import test_checkout;test_fee();test_average();test_checkout();print('12/12 fixture asserts')"
  return subprocess.run([sys.executable,"-B","-c",code],cwd=self.root,capture_output=True,text=True)
 def test_natural_pair_combined_actual_apply_and_runtime(self):
  before=self.runtime();self.assertNotEqual(before.returncode,0);self.assertIn("AssertionError",before.stderr)
  key=self.proposal()
  a=self.state.action("apply",{"id":key})["answer"];self.assertIn("Po odczycie zapisanych plików wspólny wynik: 12/12",a)
  self.unchanged(EXPECTED)
  for p,b in EXPECTED.items():self.assertEqual((self.root/p).read_bytes(),b)
  after=self.runtime();self.assertEqual(after.returncode,0,after.stderr);self.assertIn("12/12",after.stdout)
 def test_readonly_and_combined_mismatch(self):
  self.assertIn("przed 2/12, po 12/12",self.send(READ));self.assertFalse(self.state.w.groups);self.unchanged()
  p=self.root/"test_checkout.py";p.write_bytes(FILES[p.name].replace(b"== 31.5",b"== 999"))
  self.assertIn(g.HOLD,self.send(GOAL));self.assertFalse(self.state.w.groups);self.assertFalse(self.state.w.pending);self.unchanged([p.name])
 def test_unrelated_or_incomplete_no_group(self):
  self.assertIsNone(g.request(self.state.chat,"Włosy drgają, popraw","diagnosis"))
  (self.root/"test_fee.py").unlink()
  self.assertIsNone(g.request(self.state.chat,GOAL,"diagnosis"))
  self.assertFalse(self.state.w.groups)
 def test_stale_caller_test_before_approval_holds(self):
  key=self.proposal();p=self.root/"test_checkout.py";p.write_bytes(FILES[p.name]+b"# changed\n")
  with self.assertRaisesRegex(ValueError,"całej pary"):self.state.action("apply",{"id":key})
  self.unchanged([p.name])
 def test_late_stale_before_first_write_and_prior_undo(self):
  # Seed an unrelated prior ordinary text edit, then preserve its exact journal row.
  other=self.root/"notes.txt";other.write_text("before")
  k=self.state.w.propose("notes.txt","after")["proposal"];self.state.action("apply",{"id":k})
  prior=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  key=self.proposal();p=self.root/"test_checkout.py";original=project_group.prepare_temp
  def race(path,raw,mode):
   temp=original(path,raw,mode);p.write_bytes(FILES[p.name]+b"# late drift\n");return temp
  with patch.object(project_group,"prepare_temp",side_effect=race):
   with self.assertRaisesRegex(ValueError,"całej pary"):self.state.action("apply",{"id":key})
  self.unchanged([p.name]);self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone(),prior)
 def test_postwrite_test_drift_rolls_back_both(self):
  key=self.proposal();other=self.root/"test_checkout.py";replace=project_group.os.replace;changed=False
  def race(a,b):
   nonlocal changed
   replace(a,b)
   if Path(b).name=="checkout_fee.py" and not changed:
    changed=True;other.write_bytes(FILES[other.name]+b"# changed after writes\n")
  with patch.object(project_group.os,"replace",side_effect=race):
   with self.assertRaisesRegex(ValueError,"całej pary"):self.state.action("apply",{"id":key})
  self.assertTrue(changed);self.unchanged([other.name]);self.assertEqual(other.read_bytes(),FILES[other.name]+b"# changed after writes\n")
if __name__=="__main__":unittest.main()
