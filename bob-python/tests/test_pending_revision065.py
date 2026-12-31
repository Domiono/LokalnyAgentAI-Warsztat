import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,pending_revision065 as m
from pending_revision_fixture065 import *
class NoModel:
 def complete(self,*args):raise AssertionError
class FakeCoder(NoModel):
 def edit_file(self,path,source,task,lessons,error):
  assert path=="Price.py" and "100.0" in source and "200" in task
  return source.replace("100.0","200.0")
class Revision(unittest.TestCase):
 def fixture(self,go,model=None):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for k,v in FILES.items():(root/k).write_bytes(v)
   w=Workspace(root);mem=Memory(":memory:");s=gui.State(w,mem,model or NoModel())
   try:
    self.assertIn("Przygotowałem ograniczoną poprawkę",s.action("chat_send",{"text":PREP})["answer"])
    go(root,w,s,mem)
   finally:mem.db.close()
 def test_exact_real_chat_happy_and_invalid_held(self):
  def go(root,w,s,mem):
   old_id=next(iter(w.pending))
   answer=s.action("chat_send",{"text":Q})["answer"];self.assertIn(EXPECTED,answer)
   self.assertEqual(len(w.pending),1);new_id=next(iter(w.pending));self.assertNotEqual(old_id,new_id)
   self.assertIn("200.0",w.pending[new_id]["text"]);self.assertNotIn("100.0",w.pending[new_id]["text"])
   self.assertEqual((root/"Price.py").read_bytes(),FILES["Price.py"])
   self.assertIn(m.HOLD,s.action("chat_send",{"text":INVALID})["answer"]);self.assertEqual(next(iter(w.pending)),new_id)
  self.fixture(go)
 def test_model_revises_proposal_not_source(self):
  def go(root,w,s,mem):
   with patch.object(m,"preview_mode",return_value=False):
    self.assertIn(EXPECTED,s.action("chat_send",{"text":"Dopracuj tę poprawkę: użyj podstawy 200"})["answer"])
   self.assertEqual(len(w.pending),1);self.assertIn("200.0",next(iter(w.pending.values()))["text"])
   self.assertEqual((root/"Price.py").read_bytes(),FILES["Price.py"])
  self.fixture(go,FakeCoder())
 def test_stale_and_protected_hold(self):
  def go(root,w,s,mem):
   draft=next(iter(w.pending.values()));draft["asset_repair061"]=("old","new")
   self.assertIn(m.BAD,s.action("chat_send",{"text":Q})["answer"]);del draft["asset_repair061"]
   (root/"Price.py").write_bytes(FILES["Price.py"]+b"# changed\n")
   self.assertIn(m.STALE,s.action("chat_send",{"text":Q})["answer"])
   self.assertIn("100.0",draft["text"])
  self.fixture(go)
 def test_race_old_draft_retained(self):
  def go(root,w,s,mem):
   before=next(iter(w.pending));fn=m.candidate
   def race(*a,**kw):
    value=fn(*a,**kw);(root/"Price.py").write_bytes(b"# changed\n");return value
   with patch.object(m,"candidate",side_effect=race):self.assertIn(m.STALE,s.action("chat_send",{"text":Q})["answer"])
   self.assertEqual(next(iter(w.pending)),before)
  self.fixture(go)
