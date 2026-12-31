import os,base64,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,arrange_group069 as m
from arrange_group_fixture069 import *
class NoModel:
 def complete(self,*arg):raise ValueError("model not enabled")
class ArrangeGroup(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{"HOME":td,"USERPROFILE":td}):
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   def send(q):return s.action("chat_send",{"text":q})
   def create(q):return base64.b64decode(send(q)["model_archive"])
   def posts():
    create(TABLE);return create(CREATE_ROW)
   def edit(q,old,case):
    r=send(q);self.assertIn("Rozmieściłem",r["answer"]);new=base64.b64decode(r["model_archive"]);p=verify(old,new,case);anchor=s.chat.last_anchor()["arrange_group069"]
    for k in p:self.assertEqual(p[k],anchor[k])
    self.assertFalse(anchor["model_invoked"])
    if os.getenv("ARRANGE_EVAL"):
     d=Path(os.environ["ARRANGE_EVAL"]);d.mkdir(exist_ok=True);(d/(case+"-before.zip")).write_bytes(old);(d/(case+"-after.zip")).write_bytes(new)
    return new
   def held(q):
    r=send(q);self.assertEqual(r["answer"],m.BAD);self.assertNotIn("model_archive",r)
   try:
    ring=edit(RING,posts(),"ring");edit(ROW,ring,"row");edit(MOVE,create(FRAME),"move")
    for q in (OVER,TOOCLOSE,UNKNOWN):posts();held(q)
    create(SHARED);held(MOVE)
    posts();send("Oblicz 2+3");held(RING)
   finally:mem.db.close()
 def test_registration(self):
  j=(Path(__file__).resolve().parents[2]/"bob-android/src/pl/localagent/ai/MainActivity.java").read_text()
  self.assertEqual(j.count("ArrangeGroup069.request(text)"),1);self.assertEqual(j.count("ArrangeGroup069.build(getCacheDir(),arrangeGroup,partBefore)"),1)
  self.assertLess(j.index("ArrangeGroup069.request(text)"),j.index("Symmetry069.request(text)"))
if __name__=="__main__":unittest.main()
