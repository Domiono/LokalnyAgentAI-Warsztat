import unittest,tempfile,base64,os
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from creative_recipe import CreativeJobs
import gui,scene_render066 as s
from scene_render_fixture066 import Q,LOAD,BAD,INVALID,FILES,verify_bundle,verify_image,tamper
class NoModel:
 def complete(self,*arg):raise AssertionError
class Scene(unittest.TestCase):
 def test_validation(self):
  raw=FILES["prop.glb"];r=s.recipe(raw,"threequarter","studio");data,p=s.prepare_archive(raw,r);verify_bundle(data,raw)
  model,recipe=s.imported(data);self.assertEqual(model,raw);self.assertEqual(recipe,r)
  with self.assertRaises(ValueError):s.imported(tamper(data))
  with self.assertRaises(ValueError):s.scene(FILES["invalid.glb"])
  with self.assertRaises(ValueError):s.checked(raw,{**r,"samples":100})
 def test_actual_chat_no_engine(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,data in FILES.items():(root/name).write_bytes(data)
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel());state.creative=CreativeJobs(root/"creative")
   try:
    with patch.object(s,"render_job",side_effect=AssertionError("render not approved")):
     res=state.action("chat_send",{"text":Q});self.assertIn("wyłącznie geometrię",res["answer"]);data=base64.b64decode(res["model_archive"]);r,p,model=verify_bundle(data,FILES["prop.glb"]);(root/"render.zip").write_bytes(data)
     a=res["history"][-1]["local_scene_render066"];self.assertEqual(a["recipe"],r)
     with self.assertRaises(ValueError):state.action("chat_scene_render066",{"job_id":a["job_id"],"engine":"blender","confirmation":False})
     (root/"invalid.zip").write_bytes(tamper(data))
     res=state.action("chat_send",{"text":INVALID});self.assertIn("Nie wczytałem",res["answer"]);self.assertNotIn("model_archive",res)
     res=state.action("chat_send",{"text":BAD});self.assertIn("Nie przygotowałem",res["answer"]);self.assertNotIn("model_archive",res)
     res=state.action("chat_send",{"text":LOAD});verify_bundle(base64.b64decode(res["model_archive"]),FILES["prop.glb"])
     for name,data in FILES.items():self.assertEqual((root/name).read_bytes(),data)
   finally:mem.db.close()
 @unittest.skipUnless(os.environ.get("BOB_QA_BLENDER"),"Actual trusted Blender path not supplied")
 def test_actual_engine(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/"prop.glb").write_bytes(FILES["prop.glb"])
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel());state.creative=CreativeJobs(root/"creative")
   try:
    res=state.action("chat_send",{"text":Q});r,p,raw=verify_bundle(base64.b64decode(res["model_archive"]),FILES["prop.glb"])
    a=res["history"][-1]["local_scene_render066"]
    result=state.action("chat_scene_render066",{"job_id":a["job_id"],"engine":os.environ["BOB_QA_BLENDER"],"confirmation":True});self.assertIn("Blender wyrenderował rzeczywisty obraz",result["answer"])
    verify_image(base64.b64decode(result["model_archive"]),r,p)
    self.assertEqual((root/"prop.glb").read_bytes(),raw)
   finally:mem.db.close()
