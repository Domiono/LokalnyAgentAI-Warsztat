import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,symptom_repair066 as m
from symptom_clarify_fixture066 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
  self.state.action("chat_send",{"text":SEED})
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def ask(self):
  a=self.state.action("chat_send",{"text":TASK})["answer"]
  self.assertIn("Jaki powinien być wynik dla 2 i 3?",a);self.assertFalse(self.state.w.pending)
 def test_actual_dialog_and_review(self):
  self.ask()
  a=self.state.action("chat_send",{"text":REPLY})["answer"]
  self.assertIn("po zmianie 4/4",a);p=next(iter(self.state.w.pending));self.assertIn("symptom_repair066",self.state.w.pending[p])
  self.assertEqual((self.root/"Price.py").read_bytes(),SRC)
  self.state.action("apply",{"id":p});self.assertEqual((self.root/"Price.py").read_bytes(),EXPECTED)
 def test_stale_caller_holds_before_memory_write(self):
  self.ask();before=m.stored(self.state.chat);(self.root/"Caller.py").write_text("pass")
  self.assertIn(m.STALE,self.state.action("chat_send",{"text":REPLY})["answer"])
  self.assertEqual(m.stored(self.state.chat),before);self.assertFalse(self.state.w.pending)
 def test_alternate_ground_truth(self):
  self.ask();self.state.action("chat_send",{"text":"8"})
  self.assertIn("x + x * y",next(iter(self.state.w.pending.values()))["text"])
 def test_outside_question_does_not_accept_bare(self):
  self.assertIsNone(m.reply_value("7",None));self.ask();a=self.state.chat.last_anchor()
  for t in ("nie 7","7 i zapisz plik","7 albo 8"):self.assertIsNone(m.reply_value(t,a))
