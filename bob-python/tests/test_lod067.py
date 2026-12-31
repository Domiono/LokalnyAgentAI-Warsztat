import os,tempfile,unittest,base64,shutil
from pathlib import Path
from agent import Workspace,Memory
import gui,lod_job067 as l
from lod_fixture067 import Q,LOW,LOAD,BAD,INVALID,FILES,verify_bundle,verify_result,tamper
class NoModel:
 def complete(self,*arg):raise AssertionError
class Lod(unittest.TestCase):
 def test_portable(self):
  with tempfile.TemporaryDirectory() as d:
   for name,data in FILES.items():(Path(d)/name).write_bytes(data)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    def chat(q):return s.action("chat_send",{"text":q})
    res=chat(Q);blob=base64.b64decode(res["model_archive"]);verify_bundle(blob)
    with self.assertRaises(ValueError):s.action("chat_lod067",{"job_id":s.chat.last_anchor()["job_id"],"engine":"/usr/bin/blender","confirmation":False})
    (Path(d)/"lod.zip").write_bytes(blob);(Path(d)/"invalid.zip").write_bytes(tamper(blob))
    for q in (BAD,INVALID):
     res=chat(q);self.assertEqual(res["answer"],l.BAD);self.assertNotIn("model_archive",res)
    res=chat(LOAD);verify_bundle(base64.b64decode(res["model_archive"]))
    for name,data in FILES.items():self.assertEqual((Path(d)/name).read_bytes(),data)
   finally:mem.db.close()
 @unittest.skipUnless(os.getenv("BOB_QA_BLENDER") or shutil.which("blender"),"No Blender")
 def test_actual_blender(self):
  raw=FILES["relief.glb"];engine=os.getenv("BOB_QA_BLENDER") or shutil.which("blender")
  with tempfile.TemporaryDirectory() as d:
   (Path(d)/"relief.glb").write_bytes(raw)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    for q in (Q,LOW):
     prep=s.action("chat_send",{"text":q});verify_bundle(base64.b64decode(prep["model_archive"]))
     result=s.action("chat_lod067",{"job_id":s.chat.last_anchor()["job_id"],"engine":engine,"confirmation":True})
     if q==Q:verify_result(base64.b64decode(result["model_archive"]))
     else:self.assertEqual(result["answer"],l.HELD);self.assertNotIn("model_archive",result)
    self.assertEqual((Path(d)/"relief.glb").read_bytes(),raw)
   finally:mem.db.close()
