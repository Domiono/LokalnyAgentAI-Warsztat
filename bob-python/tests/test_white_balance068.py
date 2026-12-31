import base64,tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,white_balance068 as d
from white_balance_fixture068 import FILES,CASES,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class WhiteBalance(unittest.TestCase):
 def test_actual_state(self):
  with tempfile.TemporaryDirectory() as path:
   mem=Memory(":memory:");root=Path(path);state=gui.State(Workspace(path),mem,NoModel())
   for k,v in FILES.items():(root/k).write_bytes(v)
   try:
    for name,q,file,want in CASES:
     with self.subTest(case=name):
      response=state.action("chat_send",{"text":q})
      if want:
       self.assertIn("Skorygowałem balans bieli",response["answer"]);verify(base64.b64decode(response["photo_image"]),name)
      else:
       self.assertEqual(d.BAD,response["answer"]);self.assertNotIn("photo_image",response)
    self.assertEqual(FILES,{k:(root/k).read_bytes() for k in FILES})
   finally:mem.db.close()
 def test_explicit(self):
  self.assertIsNone(d.request("Czy zdjęcie fotografia.png ma właściwy balans bieli?"))
  self.assertIsNone(d.request("Nie poprawiaj balansu bieli zdjęcia fotografia.png"))
  self.assertIsNone(d.request("Zrób zdjęcie domu"))
