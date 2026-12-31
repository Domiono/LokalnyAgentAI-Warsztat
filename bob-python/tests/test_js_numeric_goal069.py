import tempfile,unittest,shutil,subprocess
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,agent,js_numeric_goal069 as j
from js_numeric_fixture069 import *
class JsNumericTest(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():p=self.root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def unchanged(self,skip=()):
  for n,b in FILES.items():
   if n not in skip:self.assertEqual((self.root/n).read_bytes(),b,n)
 def proposal(self):
  a=self.send(GOAL);self.assertIn("Przed poprawką 4/8",a);self.assertIn("8/8 prób",a);self.assertIn("Zatwierdź zapis",a);self.assertEqual(len(self.state.w.pending),1);self.unchanged();return next(iter(self.state.w.pending))
 def test_actual_natural_read_stale_save_undo(self):
  a=self.send(READ);self.assertIn("Przed poprawką 4/8",a);self.assertFalse(self.state.w.pending)
  k=self.proposal();p=self.root/"tests/second.test.js";p.write_bytes(FILES["tests/second.test.js"]+b"// drift\n")
  with self.assertRaisesRegex(ValueError,"zakres projektu"):self.state.action("apply",{"id":k})
  self.unchanged(["tests/second.test.js"]);p.write_bytes(FILES["tests/second.test.js"])
  self.assertIn("Zapisano",self.state.action("apply",{"id":k})["answer"]);self.assertEqual((self.root/TARGET).read_bytes(),EXPECTED);self.unchanged([TARGET])
  self.state.undo.propose(self.state.w);self.state.action("apply",{"id":next(iter(self.state.w.pending))});self.unchanged()
 def test_actual_late_stale_preserves_previous_undo(self):
  notes=self.root/"notes.txt";notes.write_text("before")
  k=self.state.w.propose("notes.txt","after")["proposal"];self.state.action("apply",{"id":k});prior=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  k=self.proposal();p=self.root/"tests/second.test.js";original=agent.tempfile.NamedTemporaryFile
  def race(*args,**kwargs):
   temp=original(*args,**kwargs);p.write_bytes(FILES["tests/second.test.js"]+b"// late drift\n");return temp
  with patch.object(agent.tempfile,"NamedTemporaryFile",side_effect=race):
   with self.assertRaisesRegex(ValueError,"zakres projektu"):self.state.action("apply",{"id":k})
  self.unchanged(["tests/second.test.js"]);self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone(),prior)
 def test_unsupported_conflicting_tests_and_exact_numeric(self):
  s={n:b.decode() for n,b in FILES.items()};p="tests/second.test.js"
  for extra in ["assert.equal(charge(8,2),999);","assert.equal(charge(8,2),16 + 1);","process.exit(0);","assert.equal(charge(8,2),16.01);"]:
   with self.assertRaises(ValueError):j.inspect({**s,p:s[p]+extra})
  self.assertFalse(j.same(-0.0,0.0));self.assertFalse(j.same(0.1+0.2,0.3))
  self.assertEqual(j.evaluate(["a","b"],"a + b",[(0.1,0.2,0.3)]),[False])
  self.assertEqual(j.evaluate(["a"],"-a",[(-0.0,0.0)]),[True])
 def test_exact_second_precedence_candidate(self):
  s={n:b.decode() for n,b in ALT.items()};r=j.inspect(s);self.assertEqual(r[1],ALT_TARGET);self.assertEqual(r[2].encode(),ALT_EXPECTED)
  self.assertIn("4/4",j.inspect({**s,ALT_TARGET:r[2]})[0])
 @unittest.skipUnless(shutil.which("node"),"local Node unavailable")
 def test_trusted_actual_node_before_after_two_projects(self):
  for files,path,expected in [(FILES,TARGET,EXPECTED),(ALT,ALT_TARGET,ALT_EXPECTED)]:
   with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    for n,b in files.items():p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    def run():
     # These are our trusted synthetic fixture files, never run by Bob.
     return [subprocess.run([shutil.which("node"),str(root/p)],cwd=root,capture_output=True,timeout=10) for p in files if j.test_path(p)]
    before=run();self.assertTrue(any(x.returncode!=0 and b"ERR_ASSERTION" in x.stderr for x in before))
    r=j.inspect({n:b.decode() for n,b in files.items()});self.assertEqual(r[2].encode(),expected);(root/path).write_bytes(r[2].encode())
    after=run();self.assertTrue(all(x.returncode==0 for x in after),[x.stderr for x in after]);print("PASS actual trusted Node before assertion failure / after all tests",path,flush=True)
