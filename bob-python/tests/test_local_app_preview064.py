import unittest,tempfile
from pathlib import Path
import gui,local_app_preview064 as a
from agent import Workspace,Memory
from local_app_preview_fixture064 import Q,FORM,ASK,MODIFIED
class NoModel:
 def complete(self,*args):raise AssertionError
class AppPreview(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):
  self.mem.db.close();self.tmp.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})
 def test_actual(self):
  self.assertIn(a.HOLD,self.send(ASK)["answer"]);r=self.send(Q);self.assertTrue(r["history"][-1]["local_app064"])
  r=self.send(ASK);self.assertTrue(r["history"][-1]["local_app_auto064"]);raw=(self.root/"proba.html").read_bytes()
  t=self.state.action("local_app_preview064",{})["ticket"];self.assertEqual(self.state.local_app_ticket[0],t);self.assertEqual(self.state.local_app_ticket[2],raw)
 def test_tamper(self):
  self.send(Q);(self.root/"proba.html").write_bytes(MODIFIED)
  with self.assertRaises(ValueError):self.state.action("local_app_preview064",{})
  self.assertIn(a.HOLD,self.send(ASK)["answer"])
 def test_form(self):
  self.send(FORM);raw=(self.root/"proba-form.html").read_bytes();self.assertEqual(a.verified(self.state.chat,self.state.chat.last_anchor()),raw)
 def test_injected_anchor_and_unrelated(self):
  self.send(Q);anchor=self.state.chat.last_anchor()
  for changes in ({"body":"cena razy alert(1)"},{"project":"different"},{"name":"../proba.html"},{"sha":"0"*64}):
   with self.assertRaises(ValueError):a.verified(self.state.chat,{**anchor,**changes})
  self.send("Jak masz na imie?");self.assertIn(a.HOLD,self.send(ASK)["answer"])
