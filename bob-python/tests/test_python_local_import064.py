import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui
import python_local_import064 as a
from python_local_import_fixture064 import FILES,Q,EXPECTED,CHANGED
class NoModel:
 def complete(self,*args):raise AssertionError
class LocalImport(unittest.TestCase):
 def with_data(self,changes,fn):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,body in {**FILES,**changes}.items():(root/name).write_bytes(body)
   fn(root,Workspace(root))
 def test_candidate(self):
  def go(root,w):
   self.assertIn(EXPECTED,a.prepare(w,*a.request(Q)));self.assertEqual((root/"main.py").read_bytes(),FILES["main.py"])
   self.assertEqual(len(w.pending),1);p=next(iter(w.pending.values()));self.assertTrue(p.get("exact_old"))
  self.with_data({},go)
 def test_ambiguous_or_present(self):
  for mods in ({"unrelated.py":FILES["rates_new.py"]},{"old_rates.py":FILES["rates_new.py"]},{"requirements.txt":b"old-rates\n"},{"main.py":b"from old_rates import calc, total\nfrom old_rates import calc\n"}):
   def go(root,w):
    with self.assertRaises((ValueError,OSError)):a.prepare(w,*a.request(Q))
    self.assertFalse(w.pending)
   self.with_data(mods,go)
 def test_no_external_or_nested(self):
  for mods in ({"rates_new.py":b"def wrapper():\n    def calc(x):\n        return x\n    def total(xs):\n        return 2\n"},{"rates_new.py":b"@decorator\ndef calc(x):\n    return x\ndef total(xs):\n    return 2\n"}):
   self.with_data(mods,lambda r,w:self.assertRaises(ValueError,a.prepare,w,*a.request(Q)))
 def test_actual_chat(self):
  def go(root,w):
   mem=Memory(":memory:");s=gui.State(w,mem,NoModel())
   try:
    result=s.action("chat_send",{"text":Q});self.assertIn(EXPECTED,result["answer"]);self.assertEqual((root/"main.py").read_bytes(),FILES["main.py"])
    self.assertEqual(len(w.pending),1)
   finally:mem.db.close()
  self.with_data({},go)
