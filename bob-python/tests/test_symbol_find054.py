import tempfile,unittest
from pathlib import Path
from agent import Workspace
from symbol_find054 import request,run
class TestSymbol(unittest.TestCase):
 def test_named(self):
  self.assertEqual(request("Gdzie jest funkcja Move w projekcie?"),"Move")
  self.assertIsNone(request("Gdzie jest funkcja ../"))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)
   (p/"a.py").write_text('"""\ndef Move(): pass\n"""\ndef Move(x):\n    return x\nasync def Move(x):\n    return x\n# def Move():\ndef MoveMore(): pass\n')
   (p/"b.gd").write_text('static func Move():\n\tpass\nfunc move():\n\tpass\n')
   (p/"ignore.txt").write_text("def Move():")
   (p/"secret.py").write_text("def Move():")
   before={x.name:x.read_bytes() for x in p.iterdir()}
   r=run(Workspace(p),"Move")
   for s in ("funkcji Move: 3","a.py:4","a.py:6","b.gd:1","Sprawdzono 2"):
    self.assertIn(s,r)
   for s in ("a.py:2","secret.py","ignore.txt","b.gd:3","return x"):
    self.assertNotIn(s,r)
   self.assertEqual(before,{x.name:x.read_bytes() for x in p.iterdir()})
 def test_unclosed(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/"a.py").write_text('"""\ndef fake():\n')
   r=run(Workspace(p),"fake");self.assertIn("fake: 0",r);self.assertIn("Wynik ograniczony",r)
