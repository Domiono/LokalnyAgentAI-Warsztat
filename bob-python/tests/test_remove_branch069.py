import os,base64,tempfile,unittest,copy
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,remove_branch069 as m
from remove_branch_fixture069 import *
class NoModel:
 def complete(self,*arg):raise ValueError("model not enabled")
class RemoveBranch(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{"HOME":td,"USERPROFILE":td}):
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   def send(q):return s.action("chat_send",{"text":q})
   def create(q):return base64.b64decode(send(q)["model_archive"])
   def deep():
    create(TABLE);create(OFFSET);create(UP);return create(ROW)
   def held(q):
    r=send(q);self.assertEqual(r["answer"],m.BAD);self.assertNotIn("model_archive",r)
   def edit(q,old,case):
    r=send(q);self.assertIn("Odłączyłem z modelu zespół",r["answer"]);new=base64.b64decode(r["model_archive"]);p=verify(old,new,case);anchor=s.chat.last_anchor()["remove_branch069"]
    for k in p:self.assertEqual(p[k],anchor[k])
    self.assertFalse(anchor["model_invoked"]);self.assertIsNotNone(s.chat.db.execute("SELECT archive FROM chat_media WHERE archive=?",(old,)).fetchone())
    if os.getenv("REMOVE_EVAL"):
     d=Path(os.environ["REMOVE_EVAL"]);d.mkdir(exist_ok=True);(d/(case+"-before.zip")).write_bytes(old);(d/(case+"-after.zip")).write_bytes(new)
   try:
    edit(DEEP,deep(),"deep");held(DEEP)
    edit(EDIT,create(SECOND),"offset")
    create(STAND);held(SHARED)
    create(SECOND);held(ALL)
    create(SECOND);held(LEAF)
    create(SECOND);send("Oblicz 2+3");held(EDIT)
   finally:mem.db.close()
 def test_uv_phase(self):
  from creative_recipe import validate_recipe
  from absolute_model064 import recipe,request
  r=recipe(request(SECOND));self.assertNotIn("uv_phase_index",r["parts"][0]);self.assertEqual(validate_recipe(r),r)
  for phase in (-1,40,1.25,True,"2"):
   changed=copy.deepcopy(r);changed["parts"][0]["uv_phase_index"]=phase
   with self.assertRaises(ValueError):validate_recipe(changed)
 def test_registration(self):
  j=(Path(__file__).resolve().parents[2]/"bob-android/src/pl/localagent/ai/MainActivity.java").read_text()
  self.assertEqual(j.count("RemoveBranch069.request(text)"),1);self.assertEqual(j.count("RemoveBranch069.build(getCacheDir(),removeBranch,partBefore)"),1)
if __name__=="__main__":unittest.main()
