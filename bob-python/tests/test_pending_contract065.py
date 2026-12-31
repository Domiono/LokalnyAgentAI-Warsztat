import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,pending_contract065 as m
from pending_contract_fixture065 import *
class NoModel:
 def complete(self,*args):raise AssertionError
class ContractReview(unittest.TestCase):
 def test_actual_staged_regression(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for k,v in FILES.items():(root/k).write_bytes(v)
   w=Workspace(root);mem=Memory(":memory:");s=gui.State(w,mem,NoModel())
   try:
    self.assertIn(m.BAD,s.action("chat_send",{"text":Q})["answer"])
    w.propose("Price.py",CHANGED)
    answer=s.action("chat_send",{"text":Q})["answer"]
    self.assertIn(REGRESSION,answer);self.assertIn("Main.py:2",answer);self.assertIn("Other.py:2",answer);self.assertIn("Nie zalecam zapisu",answer)
    self.assertEqual(len(w.pending),1)
    self.assertEqual({k:(root/k).read_bytes() for k in FILES},FILES)
    (root/"Price.py").write_bytes(FILES["Price.py"]+b"# changed\n")
    self.assertIn(m.STALE,s.action("chat_send",{"text":Q})["answer"])
   finally:mem.db.close()
 def test_safe_real_patch(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for k,v in FILES.items():(root/k).write_bytes(v)
   w=Workspace(root);mem=Memory(":memory:");s=gui.State(w,mem,NoModel())
   try:
    self.assertIn("Przygotowałem ograniczoną poprawkę",s.action("chat_send",{"text":PREP})["answer"])
    self.assertIn(EXPECTED,s.action("chat_send",{"text":Q})["answer"])
    self.assertEqual({k:(root/k).read_bytes() for k in FILES},FILES)
   finally:mem.db.close()
 def test_removal_shadow_and_alias(self):
  old=FILES["Price.py"].decode()
  out=m.inspect("Price",old,"def new(a,b):\n return 0\n",[("main.py","from Price import discount\nimport Price as p\np.discount(1,2)\n")])
  self.assertIn("import discount",out);self.assertIn("kandydaci na regresje 2",out)
  out=m.inspect("Price",old,CHANGED,[("main.py","from Price import discount\ndiscount=another\ndiscount(1,2)\n")])
  self.assertIn("kandydaci na regresje 0",out);self.assertIn("Zakres niepełny",out)
 def test_unsupported_and_no_before_regression(self):
  old=FILES["Price.py"].decode()
  out=m.inspect("Price",old,CHANGED,[("main.py","from Price import discount\ndiscount(1)\ndiscount(*(1,2))\n")])
  self.assertIn("kandydaci na regresje 0",out);self.assertIn("Zakres niepełny",out)
  with self.assertRaises(ValueError):m.inspect("Price",old,"def broken(",[])
 def test_stale_caller(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for k,v in FILES.items():(root/k).write_bytes(v)
   w=Workspace(root);mem=Memory(":memory:");s=gui.State(w,mem,NoModel());w.propose("Price.py",CHANGED)
   actual=m.inspect
   def race(*a,**kw):
    result=actual(*a,**kw);(root/"Main.py").write_bytes(b"# external edit\n");return result
   try:
    with patch.object(m,"inspect",side_effect=race):self.assertIn(m.STALE,s.action("chat_send",{"text":Q})["answer"])
   finally:mem.db.close()
