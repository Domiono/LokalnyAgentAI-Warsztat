import base64,tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
from creative_recipe import CreativeJobs
import gui,multi_outline068 as s
from multi_outline_fixture068 import CASES,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class MultiOutline(unittest.TestCase):
 def test_actual_state(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel());state.creative=CreativeJobs(Path(d)/"creative")
   try:
    for name,q,h,loops,_,_2 in CASES:
     with self.subTest(case=name):
      response=state.action("chat_send",{"text":q})
      if loops:
       self.assertIn("niezależnymi otworami na wylot",response["answer"]);verify(base64.b64decode(response["model_archive"]),name)
      else:
       self.assertIn("Nie utworzyłem jednej bryły z niezależnymi otworami",response["answer"]);self.assertNotIn("model_archive",response)
   finally:mem.db.close()
 def test_proven_routes_preserved(self):
  from hollow_outline_fixture067 import Q,BAD
  from scene_goal_fixture068 import CASES as C
  for q in (Q,BAD,*[v[1] for v in C]):self.assertIsNone(s.request(q))
