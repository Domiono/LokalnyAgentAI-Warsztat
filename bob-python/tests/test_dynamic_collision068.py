import base64,tempfile,unittest
from pathlib import Path
import dynamic_collision068 as d
from dynamic_collision_fixture068 import *
from agent import Memory,Workspace
import gui
class NoModel:
 def complete(self,*a):raise AssertionError
class DynamicCollision(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as td:
   f=fixtures()
   for n,b in f.items():(Path(td)/n).write_bytes(b)
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   try:
    for name,q,file,want in CASES:
     r=s.action("chat_send",{"text":q})
     if want:self.assertIn("Przygotowałem ruchomy obiekt",r["answer"]);verify(base64.b64decode(r["model_archive"]),name,f[file])
     else:self.assertEqual(r["answer"],d.BAD);self.assertNotIn("model_archive",r)
    self.assertEqual({p.name:p.read_bytes() for p in Path(td).iterdir()},f)
   finally:mem.db.close()
 def test_scope(self):
  self.assertIsNone(d.request("Utwórz statyczną kolizję Godot z GLB prop.glb"))
  self.assertIsNone(d.request("Usuń kolizję Godot z GLB prop.glb"))
  with self.assertRaises(ValueError):d.build(model(),0)
  doc,data=parse(model());doc["nodes"][0]["name"]="crate-rigid"
  with self.assertRaises(ValueError):d.build(pack(doc,data),4)
if __name__=="__main__":unittest.main()
