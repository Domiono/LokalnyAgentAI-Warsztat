import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui,natural_read_plan066 as n
from agent import Workspace,Memory
from natural_read_plan_fixture066 import FILES,QUESTIONS,MIXED
class NoModel:
 def complete(self,*arg):raise AssertionError("deterministic local route called model")
class NaturalPlan(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_read_plans(self):
  for q,answers in QUESTIONS:
   with self.subTest(q=q):
    actual=self.send(q)
    for a in answers:self.assertIn(a,actual)
  self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},FILES)
 def test_held_before_any_read(self):
  with patch.object(n.artifact.json_keys052,"run",side_effect=AssertionError("premature read")):
   for q,wanted in MIXED:
    with self.subTest(q=q):self.assertIn(wanted,self.send(q))
  self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},FILES)
  self.assertFalse(self.state.w.pending);self.assertFalse(self.state.w.groups)
 def test_regular_chat_and_explicit_batch_not_intercepted(self):
  for t in ("Zrób zdjęcie domu, a potem model 3D domu","Napisz opowiadanie, potem dodaj morał","Sprawdź kolejno: Przelicz 1 l/min na l/h; Oblicz 1+2"):
   self.assertIsNone(n.request(t),t)
