import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,function_probe059 as probe
from local_chain_fixture066 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_end_to_end_natural_python_chain(self):
  self.assertIn("Zaliczone 0/4",self.send(SAVE_PY))
  ans=self.send(TASK_PY);self.assertIn("po propozycji 4/4",ans)
  p=next(iter(self.state.w.pending));self.assertEqual((self.root/"Invoice.py").read_bytes(),PY)
  self.state.action("apply",{"id":p});self.assertEqual((self.root/"Invoice.py").read_bytes(),EXPECTED_PY)
 def test_gd_chain(self):
  self.assertIn("Zaliczone 0/3",self.send(SAVE_GD))
  ans=self.send(TASK_GD);self.assertIn("po propozycji 3/3",ans)
  p=next(iter(self.state.w.pending));self.state.action("apply",{"id":p})
  self.assertEqual((self.root/"Scale.gd").read_bytes(),EXPECTED_GD)
 def test_assignment_safety(self):
  for source in ("def f(x):\n y=other(x)\n return 0\n","def f(x):\n x=2\n return x\n","def f(x):\n y=z+2\n z=x\n return y\n","def f(x):\n y=1\n y=2\n return y\n","def f(x):\n y=2\n return y\n print(y)\n"):
   with self.assertRaises(ValueError):probe.Function(source,False)
 def test_gd_type_preserved(self):
  f=probe.Function("extends RefCounted\nfunc f(x: int) -> float:\n var y: float = x\n return y / 2\n",True)
  self.assertEqual(f.call([3]),1.5)
 def test_stale_new_case_blocks(self):
  self.send(SAVE_PY);self.send(TASK_PY);p=next(iter(self.state.w.pending))
  self.send("Zapisz testy w Invoice.py dla 1 i 1 wynik 9")
  with self.assertRaises(ValueError):self.state.action("apply",{"id":p})
  self.assertEqual((self.root/"Invoice.py").read_bytes(),PY)
 def test_ambiguous_intermediate_held_until_independent_answer(self):
  source=b"def checkout_price(x,y):\n base=x + x + y\n surcharge=base+1\n return surcharge\n"
  (self.root/"Invoice.py").write_bytes(source)
  self.send("Zapisz testy w Invoice.py dla 1 i 0 wynik 2 oraz 1 i 1 wynik 3 oraz 3 i 3 wynik 13")
  ans=self.send(TASK_PY)
  self.assertFalse(self.state.w.pending);self.assertIn("Jaki powinien być wynik",ans)
  ans=self.send("powinno być 8")
  self.assertIn("4/4",ans);self.assertIn("x * x + y",next(iter(self.state.w.pending.values()))["text"])
