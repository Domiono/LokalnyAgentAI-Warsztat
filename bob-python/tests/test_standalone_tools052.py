import unittest,tempfile
from pathlib import Path
from agent import Workspace
from standalone_tools052 import requested,prepare
class Tools(unittest.TestCase):
 def test_new_only(self):
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td);p=Path(td)/"calc.html"
   r=prepare(w,requested("Utwórz prosty kalkulator HTML w pliku calc.html"))
   self.assertFalse(p.exists());self.assertIn("Nie można dzielić przez zero",w.pending[r["proposal"]]["text"])
   p.write_text("external edit")
   with self.assertRaises((ValueError,OSError)):prepare(w,requested("Utwórz kalkulator HTML w pliku calc.html"))
   with self.assertRaises((ValueError,OSError)):w.apply(r["proposal"])
   self.assertEqual(p.read_text(),"external edit")
   self.assertIsNone(requested("Utwórz kalkulator HTML w pliku ../calc.html"))
   self.assertIsNone(requested("Utwórz kalkulator z bankowością w pliku calc.html"))
