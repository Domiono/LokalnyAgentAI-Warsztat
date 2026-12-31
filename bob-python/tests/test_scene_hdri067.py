import os,tempfile,unittest,base64
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from creative_recipe import CreativeJobs
import gui,scene_render066 as s,scene_hdri067 as h
from scene_hdri_fixture067 import Q,Q2,BAD,LOAD,INVALID,FILES,verify_bundle,verify_image,tamper
class NoModel:
 def complete(self,*arg):raise AssertionError
class Hdri(unittest.TestCase):
 def test_validate(self):
  self.assertEqual(h.check(FILES["warm.hdr"]),[64,32]);self.assertEqual(h.check(FILES["cool.hdr"]),[64,32])
  for x in (FILES["invalid.hdr"],FILES["warm.hdr"]+b"x",FILES["warm.hdr"].replace(b"-Y 32",b"-Y 99"),FILES["warm.hdr"].replace(b"FORMAT=32-bit_rle_rgbe",b"FORMAT=32-bit_rle_xyze")):
   with self.assertRaises(ValueError):h.check(x)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,data in FILES.items():(root/name).write_bytes(data)
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel());state.creative=CreativeJobs(root/"creative")
   try:
    with patch.object(s,"render_job",side_effect=AssertionError("not approved")):
     res=state.action("chat_send",{"text":Q});self.assertIn("Dołączyłem sprawdzoną mapę HDRI",res["answer"]);a=base64.b64decode(res["model_archive"]);r,p=verify_bundle(a);(root/"render.zip").write_bytes(a)
     job=res["history"][-1]["local_scene_render066"];self.assertEqual(job["recipe"],r)
     with self.assertRaises(ValueError):state.action("chat_scene_render066",{"job_id":job["job_id"],"engine":"blender","confirmation":False})
     (root/"tampered.zip").write_bytes(tamper(a))
     res=state.action("chat_send",{"text":INVALID});self.assertIn("Nie wczytałem",res["answer"]);self.assertNotIn("model_archive",res)
     res=state.action("chat_send",{"text":BAD});self.assertIn("Nie przygotowałem oświetlenia HDRI",res["answer"]);self.assertNotIn("model_archive",res)
     res=state.action("chat_send",{"text":LOAD});verify_bundle(base64.b64decode(res["model_archive"]))
     for name,data in FILES.items():self.assertEqual((root/name).read_bytes(),data)
   finally:mem.db.close()
 @unittest.skipUnless(os.environ.get("BOB_QA_BLENDER"),"Actual trusted Blender path unavailable")
 def test_real_render(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,data in FILES.items():(root/name).write_bytes(data)
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel());state.creative=CreativeJobs(root/"creative")
   try:
    results=[]
    for q,name in ((Q,"warm.hdr"),(Q2,"cool.hdr")):
     res=state.action("chat_send",{"text":q});r,p=verify_bundle(base64.b64decode(res["model_archive"]),name)
     job=res["history"][-1]["local_scene_render066"]
     out=state.action("chat_scene_render066",{"job_id":job["job_id"],"engine":os.environ["BOB_QA_BLENDER"],"confirmation":True});self.assertIn("Oświetlenie HDRI obliczone",out["answer"])
     results.append(verify_image(base64.b64decode(out["model_archive"]),r,p))
    self.assertNotEqual(results[0][1],results[1][1]);self.assertEqual(results[0][0]["subject_frame_bounds"],results[1][0]["subject_frame_bounds"])
   finally:mem.db.close()
