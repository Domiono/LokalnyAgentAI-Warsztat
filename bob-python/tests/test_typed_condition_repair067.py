import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,typed_condition_repair067 as m
from typed_condition_fixture067 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self,t=TASK):return self.state.action("chat_send",{"text":t})["answer"]
 def test_actual_both_approved(self):
  for task,path,expected in [(TASK,"check.py",EXPECTED),(TASK_GD,"check.gd",EXPECTED_GD)]:
   self.assertIn("wcześniej 2/4 prób, po zmianie 4/4",self.send(task));k=next(iter(self.state.w.pending));self.assertEqual((self.root/path).read_bytes(),FILES[path]);self.state.action("apply",{"id":k});self.assertEqual((self.root/path).read_bytes(),expected)
  self.assertEqual((self.root/"cases.csv").read_bytes(),CSV)
 def test_ambiguity_held(self):
  source='def rules(a: int, b: int, flag: bool) -> bool:\n    return flag and a < b\n'
  csv="a;b;flag;expected\nint:2;int:1;bool:true;bool:true\nint:3;int:1;bool:false;bool:false\nint:1;int:2;bool:true;bool:false\nint:4;int:2;bool:true;bool:true\n"
  with self.assertRaises(ValueError):m.candidates("rules.py",source,csv)
 def test_same_input_repetition_held(self):
  (self.root/"cases.csv").write_bytes(b"name;enabled;expected\ntekst:alice;bool:true;bool:false\ntekst:alice;bool:true;bool:false\ntekst:bob;bool:true;bool:true\ntekst:bob;bool:true;bool:true\n")
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_already_passed(self):
  (self.root/"check.py").write_bytes(EXPECTED);self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_stale_csv(self):
  self.send();k=next(iter(self.state.w.pending));(self.root/"cases.csv").write_bytes(CSV+b"\n")
  with self.assertRaisesRegex(ValueError,"Funkcja, dane testowe"):self.state.action("apply",{"id":k})
  self.assertEqual((self.root/"check.py").read_bytes(),PY)
 def test_late_stale_preserves_previous_verified_undo(self):
  (self.root/"old.py").write_text("x=1\n");k=self.state.w.propose("old.py","x=2\n")["proposal"];self.state.action("apply",{"id":k});before=self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone()
  self.send();k=next(iter(self.state.w.pending));real=tempfile.NamedTemporaryFile;injected=[]
  def mutate(*a,**kw):
   self.assertTrue(Path(kw["dir"]).samefile(self.root));handle=real(*a,**kw);(self.root/"cases.csv").write_bytes(CSV+b"\n");injected.append(True);return handle
  with patch("agent.tempfile.NamedTemporaryFile",side_effect=mutate):
   with self.assertRaisesRegex(ValueError,"Funkcja, dane testowe"):self.state.action("apply",{"id":k})
  self.assertEqual(injected,[True]);self.assertEqual((self.root/"check.py").read_bytes(),PY);self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone(),before)
