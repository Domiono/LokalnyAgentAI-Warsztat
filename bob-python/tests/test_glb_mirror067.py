import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_mirror067 as m
from glb_mirror_fixture067 import Q,Q2,BAD,FILES,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class Mirror(unittest.TestCase):
 def test_baked_geometry(self):
  for axis in "XYZ":
   for indexed in (True,False):
    a,p,r=m.build(FILES["asym.glb" if indexed else "nonindex.glb"],axis);verify(a,"XYZ".index(axis),indexed)
  with self.assertRaises(ValueError):m.build(FILES["unsupported.glb"],"X")
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,data in FILES.items():(root/name).write_bytes(data)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    for q,axis,idx in ((Q,0,True),(Q2,2,False)):
     res=s.action("chat_send",{"text":q});self.assertIn("Utworzyłem lustrzaną kopię GLB",res["answer"]);verify(base64.b64decode(res["model_archive"]),axis,idx)
    res=s.action("chat_send",{"text":BAD});self.assertIn("Nie odbiłem modelu GLB",res["answer"]);self.assertNotIn("model_archive",res)
    for name,data in FILES.items():self.assertEqual((root/name).read_bytes(),data)
   finally:mem.db.close()
