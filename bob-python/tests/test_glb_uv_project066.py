import unittest,tempfile,base64,io,zipfile
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_uv_project066 as u
from glb_uv_project_fixture066 import Q,BAD,FILES,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class UV(unittest.TestCase):
 def test_geometry(self):
  raw,p,r=u.build(FILES["panel.glb"],"XZ");verify(raw)
  with self.assertRaises(ValueError):u.build(FILES["panel.glb"],"XY")
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   with self.assertRaises(ValueError):u.build(z.read("model.glb"),"XZ")
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,data in FILES.items():(root/name).write_bytes(data)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    res=s.action("chat_send",{"text":Q});self.assertIn("Dodałem płaskie UV0",res["answer"]);verify(base64.b64decode(res["model_archive"]))
    bad=s.action("chat_send",{"text":BAD});self.assertIn("Nie utworzyłem mapowania UV",bad["answer"]);self.assertNotIn("model_archive",bad)
    for name,data in FILES.items():self.assertEqual((root/name).read_bytes(),data)
   finally:mem.db.close()
