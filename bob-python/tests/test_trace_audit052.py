import unittest,tempfile
from pathlib import Path
from agent import Workspace
from trace_audit052 import locations,requested,run
class Trace(unittest.TestCase):
 def test_mapping(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);(p/"logic").mkdir();(p/"logic"/"weather.gd").write_text("extends RefCounted\nfunc step():\n    pass\n")
   (p/"calc.py").write_text('def f():\n    return 3/0\n')
   raw='Traceback (most recent call last):\n  File "/tmp/test/calc.py", line 2, in f\nZeroDivisionError\n at: step (res://logic/weather.gd:3)\n at: other (res://missing.gd:7)\n'
   (p/"crash.txt").write_text(raw);w=Workspace(p);s=run(w,requested("Sprawdź log błędu z pliku crash.txt"))
   self.assertIn("calc.py:2",s);self.assertIn("logic/weather.gd:3",s);self.assertNotIn("/tmp/test",s);self.assertNotIn("missing.gd",s);self.assertIn("nie potwierdzona przyczyna",s)
   self.assertEqual((p/"crash.txt").read_text(),raw)
  self.assertEqual(locations('File "/other/one/calc.py", line 2',['calc.py','one/calc.py']),[])
  self.assertEqual(locations('at: res://../evil.gd:2',['evil.gd']),[])
