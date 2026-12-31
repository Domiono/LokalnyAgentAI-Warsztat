import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_assembly063 as m
from glb_assembly_fixture063 import FILES,Q,BAD,EXPECTED,verify
class NoModel:
 def complete(self,*a):raise AssertionError
class Assembly(unittest.TestCase):
 def test_shape(self):
  raw,p,r=m.build(FILES["A.glb"],FILES["B.glb"],(2,0,1));verify(raw)
  for b,t in ((FILES["Bad.glb"],(0,0,0)),(FILES["B.glb"],(101,0,0))):
   with self.assertRaises(ValueError):m.build(FILES["A.glb"],b,t)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   memory=Memory(d/'m.sqlite');s=gui.State(Workspace(d),memory,NoModel())
   try:
    res=s.action("chat_send",{"text":Q});self.assertIn(EXPECTED,res["answer"]);verify(base64.b64decode(res["model_archive"]))
    bad=s.action("chat_send",{"text":BAD});self.assertIn("Nie połączyłem",bad["answer"]);self.assertFalse(bad.get("model_archive"))
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),v)
   finally:memory.db.close()
