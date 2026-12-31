import base64,tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
from creative_recipe import CreativeJobs
import gui
from texture_light_fixture068 import FILES,CASES,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class TextureLight(unittest.TestCase):
 def test_actual_state(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");root=Path(d);state=gui.State(Workspace(d),mem,NoModel());state.creative=CreativeJobs(root/"creative")
   for k,v in FILES.items():(root/k).write_bytes(v)
   try:
    for name,q,file,want in CASES:
     with self.subTest(case=name):
      response=state.action("chat_send",{"text":q})
      if want:
       self.assertIn("Wyrównałem nierówne oświetlenie",response["answer"]);verify(base64.b64decode(response["photo_image"]),name)
      else:
       self.assertIn("Nie przygotowałem kopii",response["answer"]);self.assertNotIn("photo_image",response)
    self.assertEqual(FILES,{k:(root/k).read_bytes() for k in FILES})
   finally:mem.db.close()
