import unittest,tempfile,base64,io,zipfile
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_surface_tune066 as t
from glb_surface_tune_fixture066 import Q,BAD,FILES,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class Surface(unittest.TestCase):
 def test_geometry(self):
  raw,p,r=t.build(FILES["prop.glb"],"paint",25,80);verify(raw)
  for source,name,a,b in [(FILES["duplicate.glb"],"paint",25,80),(FILES["prop.glb"],"missing",25,80),(FILES["prop.glb"],"paint",101,80),(FILES["prop.glb"],"paint",100,100)]:
   with self.assertRaises(ValueError):t.build(source,name,a,b)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,data in FILES.items():(root/name).write_bytes(data)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    res=s.action("chat_send",{"text":Q});self.assertIn("Zmieniłem parametry PBR",res["answer"]);verify(base64.b64decode(res["model_archive"]))
    for cmd in (BAD,Q.replace("prop.glb","duplicate.glb"),Q.replace("25%","101%")):
     bad=s.action("chat_send",{"text":cmd});self.assertIn("Nie zmieniłem parametrów materiału GLB",bad["answer"]);self.assertNotIn("model_archive",bad)
    for name,data in FILES.items():self.assertEqual((root/name).read_bytes(),data)
   finally:mem.db.close()
