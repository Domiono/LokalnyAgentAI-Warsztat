import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,local_app_revision064 as a
from local_app_revision_fixture064 import Q,EDIT,CALC,CE,BAD,check
class NoModel:
 def complete(self,*args):raise AssertionError
class AppRevision(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.mem=Memory(":memory:");self.s=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.tmp.cleanup()
 def send(self,t):return self.s.action("chat_send",{"text":t})["answer"]
 def test_copy_both(self):
  self.send(Q);f1=(self.root/"fakt.html").read_bytes()
  self.assertIn("fakt-v2.html",self.send(EDIT));self.send(CALC);c1=(self.root/"koszt.html").read_bytes();self.assertIn("koszt-v2.html",self.send(CE))
  check(f1,(self.root/"fakt-v2.html").read_bytes(),c1,(self.root/"koszt-v2.html").read_bytes());self.assertEqual((self.root/"fakt.html").read_bytes(),f1);self.assertEqual((self.root/"koszt.html").read_bytes(),c1)
 def test_held(self):
  self.assertIn(a.HOLD,self.send(EDIT));self.send(Q);self.assertIn(a.HOLD,self.send(BAD));self.assertFalse((self.root/"fakt-v2.html").exists())
 def test_collision(self):
  self.send(Q);(self.root/"fakt-v2.html").write_bytes(b"untouched");self.assertIn("Nie nadpisałem",self.send(EDIT));self.assertEqual((self.root/"fakt-v2.html").read_bytes(),b"untouched")
  self.assertIn("other.html",self.send(EDIT+". Zapisz jako other.html"))
 def test_source_tamper(self):
  self.send(Q);(self.root/"fakt.html").write_bytes(b"changed");self.assertIn(a.HOLD,self.send(EDIT));self.assertFalse((self.root/"fakt-v2.html").exists())
