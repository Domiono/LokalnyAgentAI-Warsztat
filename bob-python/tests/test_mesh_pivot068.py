import base64,tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,mesh_pivot068 as p
from mesh_pivot_fixture068 import CASES,fixtures,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class Pivot(unittest.TestCase):
 def test_actual_state(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");root=Path(d);state=gui.State(Workspace(d),mem,NoModel());source=fixtures()
   for k,v in source.items():(root/k).write_bytes(v)
   try:
    for name,q,want in CASES:
     with self.subTest(case=name):
      response=state.action("chat_send",{"text":q})
      if want:
       self.assertIn("Poprawiłem punkt obrotu tylko części",response["answer"]);verify(base64.b64decode(response["model_archive"]),name,source)
      else:
       self.assertEqual(p.SAME if name=="same" else p.BAD,response["answer"]);self.assertNotIn("model_archive",response)
    self.assertEqual(source,{k:(root/k).read_bytes() for k in source})
   finally:mem.db.close()
 def test_proven_fit(self):
  self.assertIsNone(p.request("Dopasuj model GLB plik.glb do wysokości 150 cm"))
  self.assertIsNone(p.request("Odbij lustrzanie model GLB plik.glb względem lokalnej płaszczyzny X=0"))
