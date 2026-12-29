import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
from offline_checks import candidate,request_kind,replace_line,verify
TASK="Dzielenie przez zero powoduje błąd. Przy dzielniku 0 ma zwracać 0. Popraw."
PYTHON="def divide(a, b):\n    return a / b\n"
GODOT="extends RefCounted\nfunc ratio(n: float, d: float) -> float:\n    return n / d\n"
class ZeroDivisor(unittest.TestCase):
 def test_both_languages_and_ambiguity(self):
  self.assertEqual(request_kind(TASK),"zero_divisor")
  self.assertIsNone(request_kind("Dzielenie przez zero nie ma zwracać 0. Popraw"))
  for name,src in (("calc.py",PYTHON),("ratio.gd",GODOT)):
   with tempfile.TemporaryDirectory() as td:
    p=Path(td)/name;p.write_text(src);m=Memory(":memory:");s=State(Workspace(td),m,PhotoOnlyModel())
    r=s.action("chat_send",{"text":TASK});self.assertIn("bez uruchamiania modelu",r["answer"]);self.assertEqual(p.read_text(),src)
    key=r["proposals"][0]["id"];next=s.w.pending[key]["text"];self.assertTrue(verify("zero_divisor",src,next,candidate("zero_divisor",src)))
    self.assertIn("if",next);self.assertIn("else",next);m.db.close()
  self.assertIsNone(candidate("zero_divisor","def unrelated(a,b):\n    return a / b\n"))
  self.assertIsNone(candidate("zero_divisor",PYTHON+"def other():\n    pass\n"))
