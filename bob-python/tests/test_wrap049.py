import tempfile,unittest
from pathlib import Path
from agent import Agent,Workspace,Memory
from offline_checks import *
class NoModel:
 def __getattr__(self,k):raise AssertionError("no model")
CASES=[
("clock_wrap","Zegar pogody po północy pokazuje 24, 25. Ma wracać do zakresu 0 do 24. Popraw kod, nic nie zapisuj.","extends RefCounted\n\nfunc step_clock(hour: float, delta: float, rate: float) -> float:\n    return hour + delta * rate\n","return fposmod(hour + delta * rate, 24.0)"),
("angle_wrap","Kąt kamery powinien zawijać się do zakresu 0 do 360. Popraw kod, nic nie zapisuj.","extends RefCounted\n\nfunc turn_angle(angle: float, change: float) -> float:\n    return angle + change\n","return fposmod(angle + change, 360.0)")]
class Wrap(unittest.TestCase):
 def test_both_proposals_no_model_unchanged(self):
  for kind,task,source,want in CASES:
   with self.subTest(kind=kind),tempfile.TemporaryDirectory() as d:
    p=Path(d)/"world.gd";p.write_text(source)
    (Path(d)/"unrelated.gd").write_text(source.replace("step_clock","quantity").replace("hour","stock").replace("turn_angle","quantity").replace("angle","stock"))
    w=Workspace(d);a=Agent(w,Memory(":memory:"),NoModel(),False)
    r=try_offline(a,task);self.assertIsNotNone(r);self.assertEqual(r[1]["offline_rule"],kind);self.assertIn(want,w.pending[r[1]["proposal"]]["text"]);self.assertEqual(p.read_text(),source);self.assertEqual(len(w.pending),1)
 def test_ambiguous_refused(self):
  for kind,task,source,want in CASES:
   with tempfile.TemporaryDirectory() as d:
    for n in ("one.gd","two.gd"):(Path(d)/n).write_text(source)
    self.assertIsNone(try_offline(Agent(Workspace(d),Memory(":memory:"),NoModel(),False),task))
 def test_chat_route(self):
  import gui
  from chat_agent import intent
  for kind,task,source,want in CASES:
   self.assertEqual(intent(task),"diagnosis")
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/"world.gd";p.write_text(source);m=Memory(":memory:");st=gui.State(Workspace(d),m,gui.PhotoOnlyModel());r=st.action("chat_send",{"text":task});self.assertIn("bez uruchamiania modelu",r["answer"]);self.assertEqual(len(r["proposals"]),1);m.db.close()
 def test_exact_and_reject_bad(self):
  for kind,task,source,want in CASES:
   c=candidate(kind,source);self.assertTrue(verify(kind,source,replace_line(source,c),c));self.assertFalse(verify(kind,source,replace_line(source,c)+"\n",c))
   self.assertIsNone(candidate(kind,source.replace(": float",": int")))
   self.assertIsNone(candidate(kind,source+"func unrelated():\n    pass\n"))
  self.assertIsNone(request_kind("Co potrafisz?"))
