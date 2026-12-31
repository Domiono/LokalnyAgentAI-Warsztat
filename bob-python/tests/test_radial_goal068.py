import base64,tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
from creative_recipe import CreativeJobs
import gui,radial_goal068 as r
from radial_goal_fixture068 import CASES,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class Radial(unittest.TestCase):
 def test_actual_state(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel());state.creative=CreativeJobs(Path(d)/"creative")
   try:
    for name,q,want,color in CASES:
     with self.subTest(case=name):
      response=state.action("chat_send",{"text":q})
      if want:
       self.assertIn("Utworzyłem pełną bryłę obrotową lokalnie",response["answer"]);verify(base64.b64decode(response["model_archive"]),name)
      else:
       self.assertIn("Nie utworzyłem bryły obrotowej",response["answer"]);self.assertNotIn("model_archive",response)
   finally:mem.db.close()
 def test_old_syntax(self):
  from glb_lathe_fixture063 import Q,BAD
  from scene_goal_fixture068 import CASES as C
  for q in (Q,BAD,*[v[1] for v in C]):self.assertIsNone(r.request(q))
