import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from contextlib import contextmanager
import gui
from agent import Workspace,Memory
from diagnosis_fallback_fixture065 import TASK,FILES
class NoModel:
 text_available=False
 def complete(self,*a):raise AssertionError("unexpected model")
class Manager:
 managed_coder=True
 warning=""
 @contextmanager
 def coding(self):
  raise ValueError("RAM preflight")
  yield None
class Fallback(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():
   f=self.root/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v.encode())
  self.mem=Memory(":memory:")
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def check(self,state):
  got=state.action("chat_send",{"text":TASK})["answer"]
  self.assertIn("bez modelu",got);self.assertIn("Podejrzany plik: core/logic.py",got)
  self.assertIn("Jawne wywołanie z panel.py:2",got);self.assertIn("wiersz 2, niezamknięty nawias",got)
  self.assertFalse(state.w.pending);self.assertFalse(state.w.groups)
  for k,v in FILES.items():self.assertEqual((self.root/k).read_bytes(),v.encode())
 def test_actual_state(self):self.check(gui.State(Workspace(self.root),self.mem,NoModel()))
 def test_failed_managed_start(self):
  with patch("chat_agent.preview_mode",return_value=True):self.check(gui.State(Workspace(self.root),self.mem,Manager()))
 def test_unrelated_error_not_swallowed(self):
  class Entered(Manager):
   @contextmanager
   def coding(self):yield object()
  s=gui.State(Workspace(self.root),self.mem,Entered())
  with patch("chat_agent.preview_mode",return_value=True),patch("chat_agent.ChatAgent.code_task",side_effect=ValueError("test rejection")):
   got=s.action("chat_send",{"text":TASK})["answer"]
  self.assertIn("test rejection",got);self.assertNotIn("bez modelu",got)
 def test_ordinary_write_not_fallback(self):
  from diagnosis_fallback065 import eligible
  self.assertFalse(eligible("writing","Napisz bajkę o przycisku"))
