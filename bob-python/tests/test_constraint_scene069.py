import base64,tempfile,unittest,os
from unittest.mock import patch
from agent import Workspace,Memory
import gui,constraint_scene069 as c
from constraint_scene_fixture069 import *
from scene_host_compiler068 import request as old
class NoModel:
 def complete(self,*arg):raise AssertionError
class ConstraintScene(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as path,patch.dict(os.environ,{"HOME":path,"USERPROFILE":path}):
   mem=Memory(":memory:");state=gui.State(Workspace(path),mem,NoModel())
   try:
    for name,q,want in CASES:
     with self.subTest(case=name):
      response=state.action("chat_send",{"text":q})
      if want:
       self.assertIn("Utworzyłem lokalny model 3D z więzów",response["answer"]);r=verify(base64.b64decode(response["model_archive"]),name)
       anchor=state.chat.last_anchor()["constraint_scene069"];self.assertEqual(anchor["artifact_sha256"],r["artifact_sha"]);self.assertFalse(anchor["model_invoked"]);self.assertEqual(anchor["verified_steps"],["derive","build","verify"])
      else:self.assertEqual(response["answer"],c.BAD);self.assertNotIn("model_archive",response)
   finally:mem.db.close()
 def test_old_and_plan_tamper(self):
  from scene_goal_fixture068 import CASES as legacy
  for x in legacy:
   q=x[1];oldplan=old(q)
   if oldplan:self.assertIsNone(c.request(q))
  for _,q,want in CASES:
   if want:self.assertFalse(old(q));self.assertTrue(c.request(q))
  q=Q1;cmd=c.request(q);rows=cmd[0];rows[0]=tuple([*rows[0][:3],"100",*rows[0][4:]])
  with self.assertRaises((ValueError,TypeError,KeyError)):c.check_constraints(c.request(q)[0],c.assembly(rows)[0])
if __name__=="__main__":unittest.main()
