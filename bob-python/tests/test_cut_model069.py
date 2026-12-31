import os,base64,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,cut_model069 as m
from cut_model_fixture069 import *
class NoModel:
 def complete(self,*arg):raise ValueError("model not enabled")
class Cut(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{"HOME":td,"USERPROFILE":td}):
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   def send(q):return s.action("chat_send",{"text":q})
   def create(q):return base64.b64decode(send(q)["model_archive"])
   def edit(q,old,case):
    r=send(q);self.assertIn("Wyciąłem prostokątny otwór",r["answer"]);new=base64.b64decode(r["model_archive"]);p=verify(old,new,case);anchor=s.chat.last_anchor()["cut_model069"]
    self.assertEqual(p["artifact_sha256"],anchor["artifact_sha256"]);self.assertFalse(anchor["model_invoked"])
    if os.getenv("CUT_EVAL"):
     d=Path(os.environ["CUT_EVAL"]);d.mkdir(exist_ok=True);(d/(case+"-before.zip")).write_bytes(old);(d/(case+"-after.zip")).write_bytes(new)
   def held(q):
    r=send(q);self.assertEqual(r["answer"],m.BAD);self.assertNotIn("model_archive",r)
   try:
    edit(CUT,create(TABLE),"center");held(CUT);edit(OFFSET,create(BLOCK),"offset")
    for q in (LARGE,SUPPORT,UNKNOWN):create(TABLE);held(q)
    create(MIXED);held(OFFSET)
    create(TABLE);send("Oblicz 2+3");held(CUT)
   finally:mem.db.close()
 def test_registration(self):
  j=(Path(__file__).resolve().parents[2]/"bob-android/src/pl/localagent/ai/MainActivity.java").read_text()
  self.assertEqual(j.count("CutModel069.request(text)"),1);self.assertEqual(j.count("UnionModel069.build(getCacheDir(),partBefore,cutModel)"),1);self.assertLess(j.index("CutModel069.request(text)"),j.index("UnionModel069.request(text)"))
if __name__=="__main__":unittest.main()
