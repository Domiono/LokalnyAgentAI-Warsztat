import base64,tempfile,unittest,os
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,part_material069 as p
from part_material_fixture069 import *
class NoModel:
 def complete(self,*arg):raise AssertionError
class PartMaterial(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{"HOME":td,"USERPROFILE":td}):
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   def send(q):return s.action("chat_send",{"text":q})
   def create(q):return base64.b64decode(send(q)["model_archive"])
   def edit(q,old,case):
    prev=s.chat.last_anchor();resp=send(q);self.assertIn("Zmieniłem materiał lub kolor tylko wskazanych części",resp["answer"]);new=base64.b64decode(resp["model_archive"]);proof=verify(old,new,case);anchor=s.chat.last_anchor()
    self.assertEqual(proof["selected"],anchor["part_material069"]["selected"]);self.assertEqual(proof["changed"],anchor["part_material069"]["changed"]);self.assertEqual(proof["artifact_sha256"],anchor["part_material069"]["artifact_sha256"]);self.assertFalse(anchor["part_material069"]["model_invoked"])
    from local_blender059 import revision
    self.assertEqual(anchor["previous_sketch"],revision(prev));return new
   try:
    original=create(STAND);wood=edit(WOOD,original,"wood");color=edit(COLOR,wood,"color");edit(STONE,color,"stone");edit(LEGS,create(TABLE),"legs")
   finally:mem.db.close()
 def test_holds_and_scope(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{"HOME":td,"USERPROFILE":td}):
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   def send(q):return s.action("chat_send",{"text":q})
   try:
    for source,q in ((STAND,UNKNOWN),(STAND,SAME)):
     self.assertIn("model_archive",send(source));r=send(q);self.assertEqual(r["answer"],p.BAD);self.assertNotIn("model_archive",r)
    send(STAND);send("Oblicz 2+3");r=send(STALE);self.assertEqual(r["answer"],p.BAD);self.assertNotIn("model_archive",r)
    from model_material_fixture067 import Q,Q2,EDIT_WOOD,verify as old_verify
    for q in (Q,Q2,EDIT_WOOD):self.assertIsNone(p.request(q))
    old_verify(base64.b64decode(send(Q)["model_archive"]),"chair_default")
   finally:mem.db.close()
  with self.assertRaises(ValueError):p.select([{"name":"boki"},{"name":"boki_1"},{"name":"boki_2"}],"boki")
  with self.assertRaises(ValueError):p.select([{"name":"boki_1"},{"name":"boki_3"},{"name":"podstawa"}],"boki")
 def test_android_dispatch(self):
  s=(Path(__file__).resolve().parents[2]/"bob-android/src/pl/localagent/ai/MainActivity.java").read_text(encoding="utf-8")
  route="final PartMaterial069.Cmd partMaterial=PartMaterial069.request(text);";self.assertEqual(s.count(route),1)
  a=s.index(route);b=s.index("final ModelMaterial067.Cmd modelMaterial=ModelMaterial067.request(text);");self.assertLess(a,b);self.assertIn("PartMaterial069.build(getCacheDir(),partMaterial,materialBefore)",s[a:b])
if __name__=="__main__":unittest.main()
