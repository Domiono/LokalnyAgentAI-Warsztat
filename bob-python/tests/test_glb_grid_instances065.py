import base64,tempfile,unittest
from pathlib import Path
import glb_grid_instances065 as g
from glb_grid_instances_fixture065 import Q,BAD,fixture,verify
import gui
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected inference")
class TestGlbGridInstances(unittest.TestCase):
 def test_ui_transform_shared_bin(self):
  raw=fixture()
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"prop.glb";p.write_bytes(raw)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   r=s.action("chat_send",{"text":Q});self.assertIn("Rozstawiłem 6 kopii",r["answer"]);verify(base64.b64decode(r["model_archive"]),raw)
   r=s.action("chat_send",{"text":BAD});self.assertEqual(r["answer"],g.BAD);self.assertNotIn("model_archive",r)
   self.assertEqual(p.read_bytes(),raw);mem.db.close()
 def test_limits(self):
  raw=fixture()
  for args in ((1,1,100,150),(9,9,100,150),(3,2,10,10)):
   with self.assertRaises(ValueError):g.grid(raw,*args)
  self.assertIsNone(g.request("Czy rozstawisz obiekty?"))
if __name__=="__main__":unittest.main()
