import tempfile,unittest
from pathlib import Path
from agent import Workspace
from numeric_sample052 import request,run
class Sample(unittest.TestCase):
 def test_named_pure(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);(p/"price.py").write_text("def net(x,y):\n    return x * (1-y)\n");(p/"speed.gd").write_text("extends RefCounted\nfunc step(a: float,b: float) -> float:\n    return a / b\n")
   w=Workspace(p);self.assertIn("Przykład zgodny",run(w,request("Sprawdź funkcję net w pliku price.py dla 100; 0,1 oczekuję 90")))
   self.assertIn("Przykład niezgodny",run(w,request("Sprawdź funkcję step w pliku speed.gd dla 10; 2 oczekuję 2")))
   (p/"bad.py").write_text("def f(x):\n    return __import__('os').system('echo fake')\n")
   self.assertIn("Nie mogę bezpiecznie",run(w,request("Przetestuj funkcję f w pliku bad.py dla 1 oczekiwany wynik 0")))
   self.assertIn("Nie mogę bezpiecznie",run(w,request("Przetestuj funkcję step w pliku speed.gd dla 1; 0 oczekiwany wynik 0")))
