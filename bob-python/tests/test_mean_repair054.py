import tempfile,unittest
from pathlib import Path
from agent import Workspace
from bounded_repair052 import request,prepare,candidate
class Mean(unittest.TestCase):
 def test_named(self):
  self.assertEqual(request("Popraw średnią z dwóch liczb w pliku average.py"),("mean","average.py"))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"average.py";old='def average(a: float,b: float) -> float:\n    return a + b / 2\n';p.write_text(old)
   w=Workspace(d);proposal,desc=prepare(w,("mean","average.py"))
   self.assertEqual(p.read_text(),old)
   self.assertIn("return (a + b) / 2.0",w.pending[proposal["proposal"]]["text"])
   self.assertIn("suma przed dzieleniem",desc)
   ns={};exec(compile(w.pending[proposal["proposal"]]["text"],"<controlled QA fixture>","exec"),ns)
   for a in range(-20,21):
    for b in range(-20,21):self.assertEqual(ns["average"](a,b),(a+b)/2)
 def test_gd_and_reject(self):
  source="extends RefCounted\nfunc mean(a: float,b: float) -> float:\n\treturn a+b/2.0\n"
  self.assertEqual(candidate("mean",source,True),(2,"return (a + b) / 2.0"))
  for code in ("def average(a,b):\n    return (a+b)/2\n","def total(a,b):\n    return a+b/2\n","def average(a,b)->int:\n    return a+b/2\n","def average(a,b):\n    return a+b/3\n"):
   self.assertIsNone(candidate("mean",code,False))
  self.assertIsNone(candidate("mean",source.replace("-> float","-> int"),True))
