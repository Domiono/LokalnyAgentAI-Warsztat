import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,trace_name_repair066 as m
from trace_name_fixture066 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self,t=TASK):return self.state.action("chat_send",{"text":t})["answer"]
 def test_actual_private_review_and_apply(self):
  answer=self.send();self.assertIn("potwierdziłem zgodny ostatni wiersz",answer)
  self.assertNotIn("/private_example",answer)
  key=next(iter(self.state.w.pending));row=self.state.w.pending[key]
  self.assertNotIn("/private_example",str(row))
  self.assertEqual((self.root/"invoice.py").read_bytes(),FILES["invoice.py"])
  self.assertIn("Zapisano invoice.py",self.state.action("apply",{"id":key})["answer"])
  self.assertEqual((self.root/"invoice.py").read_bytes(),EXPECTED)
  self.assertNotIn("/private_example",str(self.mem.db.iterdump()))
  self.assertFalse(any("/private_example" in x for x in self.mem.db.iterdump()))
 def test_stale(self):
  self.send();key=next(iter(self.state.w.pending));(self.root/"invoice.py").write_bytes(FILES["invoice.py"]+b"\n# changed\n")
  with self.assertRaisesRegex(ValueError,"Projekt, plik"):self.state.action("apply",{"id":key})
  self.assertIn(b"tax_amunt", (self.root/"invoice.py").read_bytes())
 def test_ambiguous_nearby(self):
  (self.root/"invoice.py").write_bytes(FILES["invoice.py"].replace(b"price, tax",b"price, tax, tax_amnt"))
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_unequal_trace_fragment(self):
  self.assertIn(m.BAD,self.send(TASK.replace("subtotal + tax_amunt","subtotal - tax_amunt")));self.assertFalse(self.state.w.pending)
 def test_global_held(self):
  (self.root/"invoice.py").write_bytes(FILES["invoice.py"]+b"\ntax_amunt=12\n")
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_dynamic_held(self):
  (self.root/"invoice.py").write_bytes(FILES["invoice.py"]+b"\nglobals()[\'tax_amunt\']=12\n")
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_other_missing_reference(self):
  (self.root/"invoice.py").write_bytes(FILES["invoice.py"].replace(b"price + 10",b"other + 10"))
  self.assertIn(m.BAD,self.send());self.assertFalse(self.state.w.pending)
 def test_plain_paste_stays_read_only(self):
  self.assertIn("Traceback Python: NameError",self.send(TASK.split("\n",1)[1]));self.assertFalse(self.state.w.pending)
 def test_other_trace_preserves_previous_read_only_route(self):
  q=TASK.replace("Napraw ten błąd","Pomoz mi naprawic ten blad").replace("NameError: name 'tax_amunt' is not defined. Did you mean: 'tax_amount'?","ZeroDivisionError: division by zero")
  self.assertIn("Traceback Python: ZeroDivisionError",self.send(q));self.assertFalse(self.state.w.pending)
 def test_final_scope_recheck_before_replace(self):
  from unittest.mock import patch
  import tempfile
  self.send();key=next(iter(self.state.w.pending));real=tempfile.NamedTemporaryFile
  injected=[]
  def changed(*a,**kw):
   destination=Path(kw["dir"])
   self.assertTrue(destination.samefile(self.root),"Race hook did not target the selected project")
   self.assertTrue(destination.samefile(self.state.w.root),"Race hook did not target the actual workspace")
   print("late-race fixture: lexical directory equality =",destination==self.root,"physical identity = True",flush=True)
   handle=real(*a,**kw)
   try:
    (self.root/"another.py").write_text("x=1\n")
    injected.append(True)
    return handle
   except BaseException:
    handle.close()
    Path(handle.name).unlink(missing_ok=True)
    raise
  try:
   with patch("agent.tempfile.NamedTemporaryFile",side_effect=changed):
    with self.assertRaisesRegex(ValueError,"Projekt, plik"):self.state.action("apply",{"id":key})
  finally:
   self.assertEqual(injected,[True],"Late-race mutation must actually execute exactly once")

  self.assertEqual((self.root/"another.py").read_text(),"x=1\n")
  self.assertEqual((self.root/"invoice.py").read_bytes(),FILES["invoice.py"])
 def test_rejected_exact_candidate_held(self):
  from unittest.mock import patch
  with patch("negative_lesson065.blocked",return_value=True):
   self.assertIn(m.negative.BLOCK,self.send())
  self.assertFalse(self.state.w.pending)
 def test_approval_negative_guard(self):
  from unittest.mock import patch
  self.send();key=next(iter(self.state.w.pending))
  with patch("negative_lesson065.blocked",return_value=True):
   with self.assertRaisesRegex(ValueError,"odrzucona"):self.state.action("apply",{"id":key})
  self.assertEqual((self.root/"invoice.py").read_bytes(),FILES["invoice.py"])
 def test_late_stale_preserves_previous_verified_undo(self):
  from unittest.mock import patch
  import tempfile
  p=self.root/"old.py";p.write_text("x=1\n")
  key=self.state.w.propose("old.py","x=2\n")["proposal"];self.state.action("apply",{"id":key})
  before=self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone()
  self.send();key=next(iter(self.state.w.pending));real=tempfile.NamedTemporaryFile
  injected=[]
  def changed(*a,**kw):
   destination=Path(kw["dir"])
   self.assertTrue(destination.samefile(self.root),"Race hook did not target the selected project")
   self.assertTrue(destination.samefile(self.state.w.root),"Race hook did not target the actual workspace")
   print("late-race fixture: lexical directory equality =",destination==self.root,"physical identity = True",flush=True)
   handle=real(*a,**kw)
   try:
    (self.root/"another.py").write_text("x=1\n")
    injected.append(True)
    return handle
   except BaseException:
    handle.close()
    Path(handle.name).unlink(missing_ok=True)
    raise
  try:
   with patch("agent.tempfile.NamedTemporaryFile",side_effect=changed):
    with self.assertRaisesRegex(ValueError,"Projekt, plik"):self.state.action("apply",{"id":key})
  finally:
   self.assertEqual(injected,[True],"Late-race mutation must actually execute exactly once")

  self.assertEqual((self.root/"another.py").read_text(),"x=1\n")
  self.assertEqual(self.state.undo.db.execute("SELECT * FROM last_local_edit").fetchone(),before)
  self.assertEqual((self.root/"invoice.py").read_bytes(),FILES["invoice.py"])
