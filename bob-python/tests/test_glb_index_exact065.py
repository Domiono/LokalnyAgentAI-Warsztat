import base64,tempfile,unittest,io,zipfile
from pathlib import Path
import glb_index_exact065 as g
from glb_index_exact_fixture065 import Q,BAD,fixtures,verify
import gui
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected inference")
class TestGlbIndexExact(unittest.TestCase):
 def test_ui_geometry_and_seams(self):
  with tempfile.TemporaryDirectory() as d:
   f=fixtures()
   for n,b in f.items():(Path(d)/n).write_bytes(b)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   r=s.action("chat_send",{"text":Q});self.assertIn("Zindeksowałem bezstratnie 2",r["answer"]);archive=base64.b64decode(r["model_archive"]);verify(archive,f["prop.glb"])
   with zipfile.ZipFile(io.BytesIO(archive)) as z:already=z.read("model.glb")
   with self.assertRaisesRegex(ValueError,"Nie znalazłem"):g.optimize(already)
   r=s.action("chat_send",{"text":BAD});self.assertEqual(r["answer"],g.BAD);self.assertNotIn("model_archive",r)
   self.assertEqual({p.name:p.read_bytes() for p in Path(d).iterdir()},f);mem.db.close()
 def test_neutral_route(self):
  self.assertIsNone(g.request("Czy można zoptymalizować model?"))
if __name__=="__main__":unittest.main()
