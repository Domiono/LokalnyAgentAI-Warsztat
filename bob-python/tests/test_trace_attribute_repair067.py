import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,trace_attribute_repair067 as m
from trace_attribute_fixture067 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self,t=TASK):return self.state.action("chat_send",{"text":t})["answer"]
 def test_actual_private_review_and_apply(self):
  self.assertIn("zgodny ostatni wiersz",self.send());key=next(iter(self.state.w.pending))
  self.assertNotIn("/private_example",str(self.state.w.pending[key]))
  self.assertEqual((self.root/"invoice.py").read_bytes(),FILES["invoice.py"])
  self.assertIn("Zapisano invoice.py",self.state.action("apply",{"id":key})["answer"])
  self.assertEqual((self.root/"invoice.py").read_bytes(),EXPECTED);self.assertEqual((self.root/"main.py").read_bytes(),FILES["main.py"])
  self.assertFalse(any("/private_example" in row[0] for row in self.mem.db.execute("SELECT content FROM chat_messages")))
 def test_stale_class(self):
  self.send();key=next(iter(self.state.w.pending));(self.root/"invoice.py").write_bytes(FILES["invoice.py"]+b"\n# changed\n")
  with self.assertRaisesRegex(ValueError,"Klasa, plik"):self.state.action("apply",{"id":key})
  self.assertEqual((self.root/"invoice.py").read_bytes(),FILES["invoice.py"]+b"\n# changed\n")
 def test_ambiguity(self):
  (self.root/"invoice.py").write_bytes(FILES["invoice.py"]+b"    def calcuat(self, price, tax):\n        return price\n")
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_unequal_trace(self):
  self.assertIn(m.BAD,self.send(TASK.replace("calcuate(price, tax)","calcuate(tax, price)")));self.assertFalse(self.state.w.pending)
 def test_inheritance_held(self):
  (self.root/"invoice.py").write_bytes(FILES["invoice.py"].replace(b"class Invoice:",b"class Invoice(Base):"))
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_dynamic_hook_held(self):
  (self.root/"invoice.py").write_bytes(FILES["invoice.py"]+b"    def __getattr__(self, x):\n        return 0\n")
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_wrong_arity(self):
  (self.root/"invoice.py").write_bytes(FILES["invoice.py"].replace(b"calculate(self, price, tax)",b"calculate(self, price, tax, extra)"))
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_plain_paste_stays_read_only(self):
  self.assertIn("Traceback Python: AttributeError",self.send(TASK.split("\n",1)[1]));self.assertFalse(self.state.w.pending)
 def test_late_stale_preserves_previous_verified_undo(self):
  from unittest.mock import patch
  p=self.root/"old.py";p.write_text("x=1\n")
  key=self.state.w.propose("old.py","x=2\n")["proposal"];self.state.action("apply",{"id":key})
  before=self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone()
  self.send();key=next(iter(self.state.w.pending));real=tempfile.NamedTemporaryFile;injected=[]
  def changed(*a,**kw):
   self.assertTrue(Path(kw["dir"]).samefile(self.root))
   handle=real(*a,**kw)
   (self.root/"another.py").write_text("x=1\n");injected.append(True)
   return handle
  try:
   with patch("agent.tempfile.NamedTemporaryFile",side_effect=changed):
    with self.assertRaisesRegex(ValueError,"Klasa, plik"):self.state.action("apply",{"id":key})
  finally:self.assertEqual(injected,[True])
  self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone(),before)
  self.assertEqual((self.root/"another.py").read_text(),"x=1\n")
  self.assertEqual((self.root/"invoice.py").read_bytes(),FILES["invoice.py"])
