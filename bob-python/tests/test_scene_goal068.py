import base64,tempfile,unittest,hashlib
from pathlib import Path
from agent import Workspace,Memory
from creative_recipe import CreativeJobs
import gui
import scene_host_compiler068 as s
from scene_goal_fixture068 import CASES,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class Goals(unittest.TestCase):
 def test_actual_state(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel());state.creative=CreativeJobs(Path(d)/"creative")
   try:
    for name,q,want in CASES:
     with self.subTest(case=name):
      response=state.action("chat_send",{"text":q})
      if want:
       self.assertIn("Utworzyłem zweryfikowany lokalny model 3D z celu",response["answer"]);blob=base64.b64decode(response["model_archive"]);verify(blob,name);anchor=state.chat.last_anchor();self.assertEqual(anchor["scene_goal068"]["artifact_sha256"],hashlib.sha256(blob).hexdigest());self.assertIs(anchor["scene_goal068"]["model_invoked"],False)
      else:
       self.assertIn("Nie przygotowałem zweryfikowanego",response["answer"]);self.assertNotIn("model_archive",response)
   finally:mem.db.close()
 def test_changed_plan_held(self):
  q=CASES[0][1];p,mode,rows,plan=s.compile_goal(q)
  rows[0]=(*rows[0][:3],"91",*rows[0][4:])
  self.assertEqual(s.run_local_goal(q,(p,mode,rows,plan))["status"],"needs_input")
  self.assertNotIn("archive",s.run_local_goal(q,(p,mode,rows,plan)))
 def test_proven_routes_preserved(self):
  from natural_composition_fixture066 import Q,Q2,BAD,AMBIG
  from solid_boolean_fixture067 import Q as B,Q2 as B2
  from model_material_fixture067 import Q as M,Q2 as M2,EDIT_WOOD
  for q in (Q,Q2,BAD,AMBIG,B,B2,M,M2,EDIT_WOOD):
   self.assertIsNone(s.request(q))
  from scene_goal_fixture068 import CASES,verify
  self.assertIsNotNone(s.request(CASES[0][1]))
