import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_godot_collision065 as c
from glb_godot_collision_fixture065 import Q,BAD,FILES,verify
class NoModel:
 def complete(self,*a):raise AssertionError
class Collision(unittest.TestCase):
 def test_shape(self):
  raw,p,r=c.build(FILES["prop.glb"]);verify(raw)
  with self.assertRaises(ValueError):c.build(FILES["skinned.glb"])
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for name,raw in FILES.items():(d/name).write_bytes(raw)
   m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    res=s.action("chat_send",{"text":Q});self.assertIn("4 trójkątów",res["answer"])
    self.assertTrue(res.get("model_archive"));verify(base64.b64decode(res["model_archive"]))
    bad=s.action("chat_send",{"text":BAD});self.assertIn("Nie przygotowałem kolizji",bad["answer"]);self.assertFalse(bad.get("model_archive"))
    for name,raw in FILES.items():self.assertEqual((d/name).read_bytes(),raw)
   finally:m.db.close()
