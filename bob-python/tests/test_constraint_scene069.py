import base64,tempfile,unittest,os
from pathlib import Path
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
 def test_actual_android_dispatch_registration_and_scope(self):
  p=Path(__file__).resolve().parents[2]/"bob-android/src/pl/localagent/ai/MainActivity.java"
  text=p.read_text(encoding="utf-8")
  # Guard against the exact integrated route disappearing while helper/parser tests pass.
  route="final ConstraintScene069.Plan constraintScene=ConstraintScene069.request(text);"
  self.assertEqual(text.count(route),1)
  a=text.index(route);b=text.index("final SceneHostCompiler068.Plan sceneGoal=SceneHostCompiler068.request(text);")
  self.assertLess(a,b);self.assertLess(b,text.index("final ModelMaterial067.Cmd modelMaterial=ModelMaterial067.request(text);"))
  self.assertIn("ConstraintScene069.execute(getCacheDir(),constraintScene)",text[a:b])
  self.assertIn("chatReply(ConstraintScene069.BAD);return",text[a:b])
  self.assertIn("chatAppendAnchor(r.answer,image,r.anchor,archive)",text[a:b])
  from app_intent_fixture069 import FIRST,ASK,BUILD
  from model_material_fixture067 import Q,Q2,EDIT_WOOD,TABLE
  from composition_model_fixture066 import Q as EXACT
  from natural_composition_fixture066 import Q as PROSE
  for q in (FIRST,ASK,BUILD,Q,Q2,EDIT_WOOD,TABLE,EXACT,PROSE):
   self.assertIsNone(c.request(q),q)
if __name__=="__main__":unittest.main()
