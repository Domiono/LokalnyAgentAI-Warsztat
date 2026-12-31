import tempfile,unittest,shutil
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,agent,esm_link_goal069 as e
from esm_link_fixture069 import *
class TestEsm(unittest.TestCase):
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
  a=self.send(GOAL);self.assertIn("W 2 plikach modułów JavaScript",a);self.assertIn("Zatwierdź zapis",a);self.assertEqual(len(self.state.w.pending),1);self.unchanged();return next(iter(self.state.w.pending))
 def test_actual_stale_approve_and_undo(self):
  a=self.send(READ);self.assertIn("W 2 plikach modułów JavaScript",a);self.assertFalse(self.state.w.pending)
  k=self.proposal();p=self.root/"src/math.js";p.write_bytes(FILES["src/math.js"]+b"// changed\n")
  with self.assertRaisesRegex(ValueError,"zakres projektu"):self.state.action("apply",{"id":k})
  self.unchanged(["src/math.js"]);p.write_bytes(FILES["src/math.js"])
  a=self.state.action("apply",{"id":k})["answer"];self.assertIn("Zapisano",a)
  self.assertEqual((self.root/TARGET).read_bytes(),EXPECTED);self.unchanged([TARGET])
  self.state.undo.propose(self.state.w);k=next(iter(self.state.w.pending));self.state.action("apply",{"id":k});self.unchanged()
 def test_late_stale_preserves_previous_undo(self):
  other=self.root/"notes.txt";other.write_text("before")
  k=self.state.w.propose("notes.txt","after")["proposal"];self.state.action("apply",{"id":k})
  prior=self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone()
  k=self.proposal();p=self.root/"src/math.js";original=agent.tempfile.NamedTemporaryFile
  def race(*args,**kwargs):
   temp=original(*args,**kwargs);p.write_bytes(FILES["src/math.js"]+b"// late drift\n");return temp
  with patch.object(agent.tempfile,"NamedTemporaryFile",side_effect=race):
   with self.assertRaisesRegex(ValueError,"zakres projektu"):self.state.action("apply",{"id":k})
  self.unchanged(["src/math.js"]);self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit WHERE id=1").fetchone(),prior)
 def test_ambiguity_dynamic_and_unknown_external_held(self):
  s={n:b.decode() for n,b in FILES.items()}
  for change in [
   {TARGET:"import {total,fee,display} from './math.js';\nexport {display};\nconst x=1;"},
   {"src/report.js":"import {fee} from './other.js';\n"},
   {"src/report.js":"import('./api.js');\n"},
   {TARGET:"export { display } from './math.js';\n"},
   {"package.json":'{"type":"module","dependencies":{"x":"1"}}'},
   {"package.json":'{"type":"commonjs","type":"module"}'},
   {"src/math.js":s["src/math.js"]+"\nexport const unknown=1,other=2;"}
  ]:
   with self.assertRaises(ValueError):e.inspect({**s,**change})
 def test_exact_static_second_alias_case(self):
  s={n:b.decode() for n,b in ALT.items()};p,new,names,callers=e.inspect(s)
  self.assertEqual(p,ALT_TARGET);self.assertEqual(new.encode(),ALT_EXPECTED);self.assertEqual(names,["readValue"])
  self.assertIsNone(e.inspect({**s,p:new}))
 def test_no_node_static_does_not_claim_link(self):
  with patch("esm_link_goal069.shutil.which",return_value=None):
   a=self.send(GOAL);self.assertIn("Nie potwierdziłem połączenia w Node",a)
   k=next(iter(self.state.w.pending));self.state.action("apply",{"id":k})
   self.assertEqual((self.root/TARGET).read_bytes(),EXPECTED)
 @unittest.skipUnless(shutil.which("node"),"local Node unavailable")
 def test_actual_node_link_two_projects_never_evaluate(self):
  for files,path,expected in [(FILES,TARGET,EXPECTED),(ALT,ALT_TARGET,ALT_EXPECTED)]:
   s={n:b.decode() for n,b in files.items()};r=e.inspect(s)
   self.assertEqual(r[1].encode(),expected);self.assertEqual(e.link_copy(s),"link_error")
   self.assertEqual(e.link_copy({**s,path:r[1]}),"linked")
   if path==TARGET:
    partial=s[path].replace("export { display };","export { display, fee };")
    self.assertEqual(e.link_copy({**s,path:partial}),"link_error")
  # Actual module containing a top-level throw links after repair. If evaluated
  # it would throw; the trusted host never calls evaluate.
