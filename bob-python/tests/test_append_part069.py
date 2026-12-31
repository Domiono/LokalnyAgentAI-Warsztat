import base64,tempfile,unittest,os
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,append_part069 as a
from append_part_fixture069 import *
class NoModel:
 def complete(self,*arg):raise ValueError("model not enabled")
class AppendPart(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{"HOME":td,"USERPROFILE":td}):
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   def send(q):return s.action("chat_send",{"text":q})
   def create():return base64.b64decode(send(TABLE)["model_archive"])
   def edit(q,old,case):
    r=send(q);self.assertIn("Dodałem",r["answer"]);new=base64.b64decode(r["model_archive"]);p=verify(old,new,case);anchor=s.chat.last_anchor()["append_part069"]
    for k in p:self.assertEqual(p[k],anchor[k])
    self.assertFalse(anchor["model_invoked"])
    if os.getenv("APPEND_EVAL"):
     d=Path(os.environ["APPEND_EVAL"]);d.mkdir(exist_ok=True);(d/(case+"-before.zip")).write_bytes(old);(d/(case+"-after.zip")).write_bytes(new)
    return new
   def hold(q):
    r=send(q);self.assertEqual(r["answer"],a.BAD);self.assertNotIn("model_archive",r)
   try:
    old=create();row=edit(ROW,old,"row");hold(COLLISION)
    row=edit(ROW,create(),"row");offset=edit(OFFSET,row,"offset");edit(UP,offset,"up")
    create();hold(BADSPAN);create();hold(BADMISSING);create();send("Oblicz 2+3");hold(ROW)
   finally:mem.db.close()
 def test_registration(self):
  j=(Path(__file__).resolve().parents[2]/"bob-android/src/pl/localagent/ai/MainActivity.java").read_text()
  self.assertEqual(j.count("AppendPart069.request(text)"),1);self.assertEqual(j.count("AppendPart069.build(getCacheDir(),appendPart,partBefore)"),1)
  self.assertLess(j.index("AppendPart069.request(text)"),j.index("PartMaterial069.request(text)"))
if __name__=="__main__":unittest.main()
