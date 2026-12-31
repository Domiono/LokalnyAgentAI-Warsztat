import base64,tempfile,unittest,os
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,footprint069 as f
from footprint_fixture069 import *
class NoModel:
 def complete(self,*arg):raise ValueError("model not enabled")
class Footprint(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{"HOME":td,"USERPROFILE":td}):
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   def send(q):return s.action("chat_send",{"text":q})
   def create(q):return base64.b64decode(send(q)["model_archive"])
   try:
    for source,q,case in ((TABLE,WIDE,"wide"),(FRAME,DEEP,"deep")):
     before=create(source);r=send(q);self.assertIn("Zmieniłem obrys części",r["answer"]);after=base64.b64decode(r["model_archive"]);p=verify(before,after,case);anchor=s.chat.last_anchor()["footprint069"]
     self.assertEqual(p["artifact_sha256"],anchor["artifact_sha256"]);self.assertEqual(p["supports"],anchor["supports"]);self.assertFalse(anchor["model_invoked"])
     if os.getenv("FOOTPRINT_EVAL"):
      d=Path(os.environ["FOOTPRINT_EVAL"]);d.mkdir(exist_ok=True);(d/(case+"-before.zip")).write_bytes(before);(d/(case+"-after.zip")).write_bytes(after)
    for source,q in ((TABLE,SHRINK),(STAND,BADBASE)):
     create(source);r=send(q);self.assertEqual(r["answer"],f.BAD);self.assertNotIn("model_archive",r)
    create(TABLE);send("Oblicz 2+3");r=send(WIDE);self.assertEqual(r["answer"],f.BAD);self.assertNotIn("model_archive",r)
   finally:mem.db.close()
 def test_registration(self):
  j=(Path(__file__).resolve().parents[2]/"bob-android/src/pl/localagent/ai/MainActivity.java").read_text()
  self.assertEqual(j.count("Footprint069.request(text)"),1);self.assertEqual(j.count("Footprint069.build(getCacheDir(),footprint,partBefore)"),1)
  self.assertLess(j.index("Footprint069.request(text)"),j.index("PartEdit067.request(text)"))
if __name__=="__main__":unittest.main()
