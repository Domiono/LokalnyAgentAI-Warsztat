import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,godot_input_repair067 as m
from godot_input_fixture067 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.p=self.root/"project.godot";self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self,t=TASK):return self.state.action("chat_send",{"text":t})["answer"]
 def test_actual_review_and_apply_undo(self):
  self.assertIn("Przygotowałem przypisanie",self.send());key=next(iter(self.state.w.pending));self.assertEqual(self.p.read_bytes(),CONFIG)
  self.assertIn("Zapisano project.godot",self.state.action("apply",{"id":key})["answer"]);self.assertEqual(self.p.read_bytes(),EXPECTED)
  self.state.undo.propose(self.state.w);key=next(iter(self.state.w.pending));self.state.action("apply",{"id":key});self.assertEqual(self.p.read_bytes(),CONFIG)
 def test_missing_action(self):
  self.p.write_bytes(CONFIG.replace(b'jump={\n"deadzone": 0.5,\n"events": []\n}\n\n',b""))
  self.assertIn("Przygotowałem przypisanie",self.send());k=next(iter(self.state.w.pending));self.state.action("apply",{"id":k});self.assertIn(b'jump={',self.p.read_bytes())
 def test_missing_input_section(self):
  self.p.write_bytes(b'config_version=5\n[application]\nconfig/name="QA"\n')
  self.assertIn("Przygotowałem przypisanie",self.send());k=next(iter(self.state.w.pending));self.state.action("apply",{"id":k});self.assertIn(b'[input]',self.p.read_bytes())
 def test_conflict(self):
  self.assertIn(m.BAD,self.send(TASK.replace("Space","W")));self.assertFalse(self.state.w.pending)
 def test_bound(self):
  self.p.write_bytes(EXPECTED);self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_unused_action(self):
  self.assertIn(m.BAD,self.send(TASK.replace("jump","unused")));self.assertFalse(self.state.w.pending)
 def test_dynamic_input(self):
  (self.root/"Player.gd").write_bytes(CODE+b"\nfunc alter():\n    InputMap.erase_action(\"jump\")\n");self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_stale_script(self):
  self.send();key=next(iter(self.state.w.pending));(self.root/"Player.gd").write_bytes(CODE+b"\n# changed\n")
  with self.assertRaisesRegex(ValueError,"Konfiguracja sterowania"):self.state.action("apply",{"id":key})
  self.assertEqual(self.p.read_bytes(),CONFIG)
 def test_late_stale_preserves_previous_verified_undo(self):
  (self.root/"old.py").write_text("x=1\n");k=self.state.w.propose("old.py","x=2\n")["proposal"];self.state.action("apply",{"id":k});before=self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone()
  self.send();k=next(iter(self.state.w.pending));real=tempfile.NamedTemporaryFile;injected=[]
  def mutate(*a,**kw):
   self.assertTrue(Path(kw["dir"]).samefile(self.root));handle=real(*a,**kw);(self.root/"Player.gd").write_bytes(CODE+b"\n# changed\n");injected.append(True);return handle
  with patch("agent.tempfile.NamedTemporaryFile",side_effect=mutate):
   with self.assertRaisesRegex(ValueError,"Konfiguracja sterowania"):self.state.action("apply",{"id":k})
  self.assertEqual(injected,[True]);self.assertEqual(self.p.read_bytes(),CONFIG);self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone(),before)
