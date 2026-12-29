import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
from offline_checks import candidate,request_kind,replace_line,verify
TASK="Popraw liniową interpolację. Przy wadze 0 ma dać wartość bieżącą, przy wadze 1 docelową. Pokaż kod bez zapisu."
PYTHON="def blend(a,b,w):\n    return a + b * w\n"
GODOT="extends RefCounted\nfunc step_blend(a: float,b: float,w: float) -> float:\n    return a + b * w\n"
class LinearBlend(unittest.TestCase):
 def test_both_languages_and_heldout(self):
  self.assertEqual(request_kind(TASK),"linear_blend")
  self.assertIsNone(request_kind("Popraw interpolację, ma być szybsza"))
  for name,src in (("camera.py",PYTHON),("camera.gd",GODOT)):
   with tempfile.TemporaryDirectory() as td:
    p=Path(td)/name;p.write_text(src);m=Memory(":memory:");s=State(Workspace(td),m,PhotoOnlyModel())
    r=s.action("chat_send",{"text":TASK});self.assertIn("bez uruchamiania modelu",r["answer"]);self.assertEqual(p.read_text(),src)
    next=s.w.pending[r["proposals"][0]["id"]]["text"];self.assertTrue(verify("linear_blend",src,next,candidate("linear_blend",src)));m.db.close()
  self.assertIsNone(candidate("linear_blend",PYTHON.replace("blend","unrelated")))
