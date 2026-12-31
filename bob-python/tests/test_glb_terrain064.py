import unittest,tempfile,base64
from pathlib import Path
import glb_terrain064 as a
from glb_terrain_fixture064 import Q,BAD,FILES,verify
from material_jobs import png_bytes
from agent import Workspace,Memory
import gui
class NoModel:
 def complete(self,*args):raise AssertionError
class Terrain(unittest.TestCase):
 def test_geometry(self):verify(a.build(FILES["Height.png"],20,10,3)[0])
 def test_hold(self):
  for raw,w,d,h in ((FILES["Color.png"],20,10,3),(FILES["Height.png"],201,10,3),(FILES["Height.png"],20,10,0),(b"not png",20,10,3)):
   with self.assertRaises((ValueError,TypeError)):a.build(raw,w,d,h)
 def test_budget(self):
  b,_,r=a.build(png_bytes(48,36,bytes([64])*(48*36),1),20,10,3)
  self.assertEqual(r["grid"],[32,32]);self.assertEqual(r["triangles"],1922);self.assertLess(len(b),500000)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   for n,b in FILES.items():(Path(d)/n).write_bytes(b)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    r=s.action("chat_send",{"text":Q});verify(base64.b64decode(r["model_archive"]))
    hold=s.action("chat_send",{"text":BAD});self.assertIn("Nie utworzyłem terenu",hold["answer"]);self.assertFalse(hold.get("model_archive"))
    self.assertEqual({n:(Path(d)/n).read_bytes() for n in FILES},FILES)
   finally:mem.db.close()
