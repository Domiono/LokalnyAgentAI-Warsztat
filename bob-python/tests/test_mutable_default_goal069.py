import tempfile,unittest,subprocess,sys
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,agent,mutable_default_goal069 as m
from mutable_default_fixture069 import *
class MutableDefaults(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def unchanged(self,skip=()):
  for n,b in FILES.items():
   if n not in skip:self.assertEqual((self.root/n).read_bytes(),b,n)
 def proposal(self):
  a=self.send(GOAL);self.assertIn("Przed poprawką 5/7",a);self.assertIn("po zmianie 7/7",a);self.assertIn("Zatwierdź zapis",a);self.assertEqual(len(self.state.w.pending),1);self.unchanged();return next(iter(self.state.w.pending))
 def test_actual_read_stale_save_undo(self):
  a=self.send(READ);self.assertIn("Przed poprawką 5/7",a);self.assertFalse(self.state.w.pending)
  k=self.proposal();p=self.root/TEST;p.write_bytes(FILES[TEST]+b"# drift\n")
  with self.assertRaisesRegex(ValueError,"zakres projektu"):self.state.action("apply",{"id":k})
  self.unchanged([TEST]);p.write_bytes(FILES[TEST])
  self.assertIn("Zapisano",self.state.action("apply",{"id":k})["answer"]);self.assertEqual((self.root/TARGET).read_bytes(),EXPECTED);self.unchanged([TARGET])
  self.state.undo.propose(self.state.w);self.state.action("apply",{"id":next(iter(self.state.w.pending))});self.unchanged()
 def test_actual_late_stale_preserves_previous_undo(self):
  notes=self.root/"notes.txt";notes.write_text("before")
  k=self.state.w.propose("notes.txt","after")["proposal"];self.state.action("apply",{"id":k});prior=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  k=self.proposal();p=self.root/TEST;original=agent.tempfile.NamedTemporaryFile
  def race(*args,**kwargs):
   temp=original(*args,**kwargs);p.write_bytes(FILES[TEST]+b"# late drift\n");return temp
  with patch.object(agent.tempfile,"NamedTemporaryFile",side_effect=race):
   with self.assertRaisesRegex(ValueError,"zakres projektu"):self.state.action("apply",{"id":k})
  self.unchanged([TEST]);self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone(),prior)
 def test_unsupported_or_no_independent_explicit_evidence_held(self):
  s={n:b.decode() for n,b in FILES.items()}
  for b in [
   s[TEST].split("def test_explicit")[0],
   s[TEST].replace('assert bag==["seed","X"]','assert bag==["seed"]'),
   s[TEST]+"\ndef test_unknown():\n    append_entry(\"x\")\n",
   s[TEST].replace('assert append_entry("B")==["B"]','assert append_entry("B")==["A","B"]'),
  ]:
   with self.assertRaises(ValueError):m.inspect({**s,TEST:b})
 def test_actual_trusted_runtime_both_default_types(self):
  for files,target,test,expected in [(FILES,TARGET,TEST,EXPECTED),(ALT,ALT_TARGET,ALT_TEST,ALT_EXPECTED)]:
   with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    for n,b in files.items():(root/n).write_bytes(b)
    def run(fn):
     # Only this repository-authored synthetic fixture is executed in QA.
     return subprocess.run([sys.executable,"-B","-c","from "+Path(test).stem+" import "+fn+"; "+fn+"()"],cwd=root,capture_output=True,timeout=10)
    before=run("test_defaults");self.assertNotEqual(before.returncode,0);self.assertIn(b"AssertionError",before.stderr)
    self.assertEqual(run("test_explicit").returncode,0)
    r=m.inspect({n:b.decode() for n,b in files.items()});self.assertEqual(r[1],target);self.assertEqual(r[2].encode(),expected);self.assertIn("5/7",r[0]);self.assertIn("7/7",r[0]);(root/target).write_bytes(r[2].encode())
    self.assertEqual(run("test_defaults").returncode,0);self.assertEqual(run("test_explicit").returncode,0)
    self.assertIsNone(m.inspect({**{n:b.decode() for n,b in files.items()},target:r[2]}))
    print("PASS actual trusted repeated default failure / explicit mutation preserved before and after / repaired isolated defaults",target,flush=True)
