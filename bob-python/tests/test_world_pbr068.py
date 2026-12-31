import base64,tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
from creative_recipe import CreativeJobs
import gui,world_pbr068 as w
from world_pbr_fixture068 import CASES,fixtures,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class WorldPbr(unittest.TestCase):
 def test_actual_state(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");root=Path(d);state=gui.State(Workspace(d),mem,NoModel());source=fixtures()
   for k,v in source.items():(root/k).write_bytes(v)
   try:
    for name,q,want in CASES:
     with self.subTest(case=name):
      response=state.action("chat_send",{"text":q})
      if want:
       self.assertIn("Nałożyłem trzy lokalne mapy PBR tylko na część",response["answer"]);verify(base64.b64decode(response["model_archive"]),name,source);self.assertEqual(state.chat.last_anchor()["kind"],"local_scene_render066")
      else:
       self.assertIn("Nie przygotowałem kopii z materiałem",response["answer"]);self.assertNotIn("model_archive",response)
    self.assertEqual(source,{k:(root/k).read_bytes() for k in source})
   finally:mem.db.close()
 def test_proven_binding(self):
  from glb_pbr_bind_fixture065 import Q,BAD
  self.assertIsNone(w.request(Q));self.assertIsNone(w.request(BAD))
