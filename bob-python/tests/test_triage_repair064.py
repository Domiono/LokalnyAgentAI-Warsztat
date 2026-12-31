import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,triage_repair064 as t
from triage_repair_fixture064 import FILES,EXPECTED,MOVED,Q,REPAIR,FIRST,PROPOSAL
class NoModel:
 def complete(self,*args):raise AssertionError
class Repair(unittest.TestCase):
 def run_case(self,fn):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for p,b in FILES.items():(d/p).parent.mkdir(parents=True,exist_ok=True);(d/p).write_bytes(b)
   w=Workspace(d);m=Memory(":memory:");s=gui.State(w,m,NoModel())
   try:fn(d,w,s)
   finally:m.db.close()
 def test_actual_proposal(self):
  def go(d,w,s):
   self.assertIn(FIRST,s.action("chat_send",{"text":Q})["answer"])
   self.assertIn(PROPOSAL,s.action("chat_send",{"text":REPAIR})["answer"])
   self.assertEqual((d/"controller.gd").read_bytes(),FILES["controller.gd"])
   w.apply(next(iter(w.pending)));self.assertEqual((d/"controller.gd").read_bytes(),EXPECTED)
  self.run_case(go)
 def test_stale_before_proposal(self):
  def go(d,w,s):
   s.action("chat_send",{"text":Q});(d/"project.godot").write_bytes(MOVED)
   self.assertIn(t.BAD,s.action("chat_send",{"text":REPAIR})["answer"]);self.assertFalse(w.pending)
  self.run_case(go)
 def test_stale_before_write(self):
  def go(d,w,s):
   s.action("chat_send",{"text":Q});s.action("chat_send",{"text":REPAIR});self.assertTrue(w.pending)
   (d/"project.godot").write_bytes(MOVED)
   with self.assertRaises(ValueError):w.apply(next(iter(w.pending)))
   self.assertEqual((d/"controller.gd").read_bytes(),FILES["controller.gd"])
  self.run_case(go)
 def test_scope_and_non_task(self):
  self.assertFalse(t.request(REPAIR,None));self.assertFalse(t.request("Napisz bajke",{"kind":"project_read","scope":"startup_triage064"}))
