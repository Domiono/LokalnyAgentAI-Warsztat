import tempfile,unittest
from pathlib import Path
from agent import Workspace
from bounded_repair052 import request,candidate,prepare
class BoundedRepairTests(unittest.TestCase):
 def test_named_alpha_and_stock(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);w=Workspace(d)
   gd="extends RefCounted\nfunc opacity(v: float) -> float:\n    return v\n"
   py="def remaining(stock, amount):\n    return stock - amount\n"
   (p/'alpha.gd').write_text(gd);(p/'inventory.py').write_text(py);(p/'decoy.gd').write_text(gd)
   a=request("Ogranicz przezroczystość w pliku alpha.gd do zakresu 0-1");s=request("Popraw stan magazynu w pliku inventory.py żeby nie spadał poniżej zera")
   # read_text normalises line endings. Compare the real source and proposal bytes.
   original_gd=(p/'alpha.gd').read_bytes()
   original_py=(p/'inventory.py').read_bytes()
   q,_=prepare(w,a)
   self.assertEqual(w.pending[q["proposal"]]["text"].encode(),original_gd.replace(b"return v",b"return clampf(v, 0.0, 1.0)"))
   self.assertEqual((p/'alpha.gd').read_bytes(),original_gd)
   q,_=prepare(w,s)
   self.assertEqual(w.pending[q["proposal"]]["text"].encode(),original_py.replace(b"return stock - amount",b"return max(0, stock - amount)"))
   self.assertEqual((p/'inventory.py').read_bytes(),original_py)
   self.assertEqual((p/'decoy.gd').read_text(),gd)
 def test_held(self):
  self.assertIsNone(candidate("alpha","def opacity(x):\n    return x*2\n",False))
  self.assertIsNone(candidate("stock","def remaining(x,y):\n    return x+y\n",False))
  self.assertIsNone(candidate("stock","def remaining(max,y):\n    return max-y\n",False))
  self.assertIsNone(request("Popraw plik a.py"))
