import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
import gui,texture_quilt066 as q
from texture_quilt_fixture066 import Q,BAD,FILES,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class Quilt(unittest.TestCase):
 def test_deterministic_pixels(self):
  raw,png,r=q.build(FILES["sample.png"],128);verify(raw)
  self.assertEqual(png,q.build(FILES["sample.png"],128)[1])
  for raw,n in ((FILES["tiny.png"],128),(FILES["sample.png"],64),(FILES["sample.png"],1024)):
   with self.assertRaises(ValueError):q.build(raw,n)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,data in FILES.items():(root/name).write_bytes(data)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    res=s.action("chat_send",{"text":Q});self.assertIn("Utworzyłem większą teksturę",res["answer"]);verify(base64.b64decode(res["model_archive"]))
    bad=s.action("chat_send",{"text":BAD});self.assertIn("Nie utworzyłem większej tekstury",bad["answer"]);self.assertNotIn("model_archive",bad)
    for name,data in FILES.items():self.assertEqual((root/name).read_bytes(),data)
   finally:mem.db.close()
