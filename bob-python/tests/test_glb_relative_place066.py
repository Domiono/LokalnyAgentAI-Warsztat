import unittest,tempfile,base64,io,zipfile
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_relative_place066 as t
from glb_relative_place_fixture066 import Q,BAD,FILES,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class RelativePlace(unittest.TestCase):
 def test_geometry(self):
  raw,p,r=t.build(FILES["layout.glb"],"cargo_group","base","nad",5);verify(raw)
  for relation in ("pod","na lewo od","na prawo od","przed","za"):
   a,p,r=t.build(FILES["layout.glb"],"cargo_group","base",relation,7)
   self.assertAlmostEqual(r["gap_m"],.07)
   self.assertEqual(r["moved_triangles"],24);self.assertEqual(r["scene_triangles"],48)
  for file,source,target,relation,gap in [("duplicate.glb","cargo_group","base","nad",5),("obstacle.glb","cargo_group","base","nad",5),("layout.glb","cargo_group","cargo","nad",5),("layout.glb","cargo_group","base","nad",10001)]:
   with self.assertRaises(ValueError):t.build(FILES[file],source,target,relation,gap)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,data in FILES.items():(root/name).write_bytes(data)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    res=s.action("chat_send",{"text":Q});self.assertIn("Ustawiłem obiekt",res["answer"]);verify(base64.b64decode(res["model_archive"]))
    for cmd in (BAD,Q.replace("layout.glb","duplicate.glb")):
     bad=s.action("chat_send",{"text":cmd});self.assertIn("Nie ustawiłem obiektu GLB",bad["answer"]);self.assertNotIn("model_archive",bad)
    for name,data in FILES.items():self.assertEqual((root/name).read_bytes(),data)
   finally:mem.db.close()
