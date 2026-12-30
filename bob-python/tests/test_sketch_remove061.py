import copy,tempfile,unittest,base64
from pathlib import Path
from sketch_parts060 import build,request as part_request
from sketch_clone061 import cloned
from sketch_remove061 import request,removed,difference,BAD
from local_blender059 import current,revision
from sketch_preview059 import latest
from test_sketch_glb060 import verify
from test_sketch_clone061 import START,ADD,RIGHT,LEFT
from test_photo_reopen054 import NoModel
from gui import State
from agent import Workspace,Memory
R="Usuń część prawy ze szkicu 3D"
class TestRemove(unittest.TestCase):
 def base(self):
  a=build(part_request(ADD),build(part_request(START)));a=cloned(a,"slupek","prawy",.2,"w prawo");return cloned(a,"slupek","lewy",.2,"w lewo")
 def test_policy(self):
  a=self.base();old=copy.deepcopy(a);b=removed(a,"prawy")
  self.assertEqual(a,old);self.assertEqual(b["parts"],[a["parts"][0],a["parts"][1],a["parts"][3]]);self.assertEqual(b["materials"],a["materials"])
  self.assertEqual(difference(a,b),"Usunięto część prawy.")
  for name in ("podstawa","missing"):
   with self.assertRaises(ValueError):removed(a,name)
  with self.assertRaises(ValueError):removed(build(part_request(START)),"podstawa")
  self.assertEqual(request(R),("prawy",));self.assertIsNone(request("Usuń plik"))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   s=State(Workspace(td),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close);s.creative.root=Path(td)/"jobs"
   for cmd in (START,ADD,RIGHT,LEFT):s.chat.send(cmd)
   before=revision(latest(s.chat.db));self.assertIn("Nie usunąłem części",s.chat.send("Usuń część podstawa ze szkicu 3D")["answer"]);self.assertEqual(revision(latest(s.chat.db)),before)
   self.assertIn("Usunięto część prawy",s.chat.send(R)["answer"]);last=revision(latest(s.chat.db))
   self.assertIn("Usunięto część prawy",s.chat.send("Porównaj szkic 3D z poprzednią wersją")["answer"])
   self.assertIn("Cofnąłem",s.chat.send("Cofnij zmianę szkicu 3D")["answer"]);self.assertEqual(revision(latest(s.chat.db)),before)
   self.assertIn("Ponowiłem",s.chat.send("Ponów zmianę szkicu 3D")["answer"]);self.assertEqual(revision(latest(s.chat.db)),last)
   job=s.chat.history()[-1]["local_blender"]["job_id"];raw=base64.b64decode(s.action("chat_sketch_glb",{"job_id":job})["data"]);doc,bounds=verify(raw)
   self.assertEqual([x["name"] for x in doc["meshes"]],["podstawa","slupek","lewy"]);self.assertIn("0.800 × 0.420 × 0.800 m",bounds)
if __name__=="__main__":unittest.main()
