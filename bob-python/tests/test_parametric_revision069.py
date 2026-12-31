import os,base64,tempfile,unittest,copy
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,parametric_revision069 as m
from parametric_revision_fixture069 import *
class NoModel:
 def complete(self,*arg):raise ValueError("model not enabled")
class ParametricRevision(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{"HOME":td,"USERPROFILE":td}):
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   def send(q):return s.action("chat_send",{"text":q})
   def create(q):return base64.b64decode(send(q)["model_archive"])
   def held(q):
    r=send(q);self.assertEqual(r["answer"],m.BAD);self.assertNotIn("model_archive",r)
   try:
    for case in CASES:
     label,source,q,*_=case
     if source:old=create(source)
     r=send(q);self.assertIn("Zmieniłem tylko wskazany parametr modelu",r["answer"]);new=base64.b64decode(r["model_archive"]);p=verify(old,new,case);anchor=s.chat.last_anchor()["parametric_revision069"]
     for k in p:self.assertEqual(p[k],anchor[k])
     self.assertFalse(anchor["model_invoked"])
     self.assertIsNotNone(s.chat.db.execute("SELECT archive FROM chat_media WHERE archive=?",(old,)).fetchone())
     if os.getenv("REVISION_EVAL"):
      d=Path(os.environ["REVISION_EVAL"]);d.mkdir(exist_ok=True);(d/(label+"-before.zip")).write_bytes(old);(d/(label+"-after.zip")).write_bytes(new)
     old=new
    create(panel.Q1);held("Zmień średnicę otworów na 19 cm")
    create(arch.Q1);held(BAD_INCOMPATIBLE)
    create(box.Q1);held(BAD_RADIUS)
    create(box.Q1);send("Oblicz 2+3");held(BAD_STALE)
    create(box.Q1);s.chat.db.execute("UPDATE chat_media SET archive=? WHERE message_id=(SELECT MAX(id) FROM chat_messages)",(b"broken",));s.chat.db.commit();held(BAD_STALE)
    create(box.Q1);a=s.chat.last_anchor();a["parametric_revision069"]["params"][3]=.11;s.chat.db.execute("UPDATE chat_anchors SET detail=? WHERE message_id=(SELECT MAX(id) FROM chat_messages)",(json.dumps(a),));s.chat.db.commit();held(BAD_STALE)
   finally:mem.db.close()
 def test_registration(self):
  j=(Path(__file__).resolve().parents[2]/"bob-android/src/pl/localagent/ai/MainActivity.java").read_text()
  self.assertEqual(j.count("ParametricRevision069.request(text,lastChatAnchor())"),1);self.assertEqual(j.count("ParametricRevision069.revise(getCacheDir(),chatMediaDir(),priorParametricRow,parametricRevision)"),1)
  for kind in ("box","arch","helix","elbow","loft","panel"):self.assertEqual(j.count('ParametricRevision069.anchor("'+kind+'",r.archive)'),1)
if __name__=="__main__":unittest.main()
