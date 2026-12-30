import copy,tempfile,unittest,base64
from pathlib import Path
from sketch_parts060 import build,request as part_request
from sketch_clone061 import cloned
from sketch_move061 import request,moved,difference,BAD
from local_blender059 import current,revision
from sketch_preview059 import latest
from test_sketch_glb060 import verify
from test_sketch_clone061 import START,ADD,RIGHT,LEFT
from test_photo_reopen054 import NoModel
from gui import State
from agent import Workspace,Memory
R="Przesuń część prawy szkicu 3D o 4 cm w prawo"
F="Przesuń część prawy szkicu 3D o 10 cm do przodu"
class TestMove(unittest.TestCase):
 def base(self):
  a=build(part_request(ADD),build(part_request(START)));a=cloned(a,"slupek","prawy",.2,"w prawo");return cloned(a,"slupek","lewy",.2,"w lewo")
 def test_policy(self):
  a=self.base();old=copy.deepcopy(a);b=moved(a,"prawy",.04,"w prawo");c=moved(b,"prawy",.1,"do przodu")
  self.assertEqual(a,old);self.assertEqual(c["parts"][:2],old["parts"][:2]);self.assertEqual(c["parts"][3],old["parts"][3]);self.assertEqual(c["materials"],old["materials"])
  self.assertAlmostEqual(c["parts"][2]["position"][0],.24);self.assertAlmostEqual(c["parts"][2]["position"][1],-.1)
  self.assertEqual(c["parts"][2]["position"][2],a["parts"][2]["position"][2]);self.assertEqual(difference(a,b),"Przesunięto część prawy o 4 cm w prawo.")
  for args in (("podstawa",.1,"w prawo"),("prawy",.2,"w lewo"),("prawy",.4,"w prawo"),("missing",.1,"w prawo")):
   with self.assertRaises(ValueError):moved(a,*args)
  self.assertEqual(request(R),("prawy","4","cm","w prawo"));self.assertIsNone(request("Przesuń plik"))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   s=State(Workspace(td),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close);s.creative.root=Path(td)/"jobs"
   for cmd in (START,ADD,RIGHT,LEFT,R,F):s.chat.send(cmd)
   anchor=latest(s.chat.db);draft=current(s.chat,anchor);last=revision(anchor)
   self.assertEqual(len(draft["recipe"]["parts"]),4);self.assertAlmostEqual(draft["recipe"]["parts"][2]["position"][1],-.1)
   self.assertEqual(s.chat.send("Przesuń część podstawa szkicu 3D o 10 cm w prawo")["answer"],BAD);self.assertEqual(revision(latest(s.chat.db)),last)
   self.assertIn("Przesunięto część prawy o 10 cm do przodu",s.chat.send("Porównaj szkic 3D z poprzednią wersją")["answer"])
   self.assertIn("Cofnąłem",s.chat.send("Cofnij zmianę szkicu 3D")["answer"])
   self.assertIn("Ponowiłem",s.chat.send("Ponów zmianę szkicu 3D")["answer"])
   self.assertEqual(revision(latest(s.chat.db)),last)
   job=s.chat.history()[-1]["local_blender"]["job_id"];raw=base64.b64decode(s.action("chat_sketch_glb",{"job_id":job})["data"]);doc,bounds=verify(raw)
   self.assertEqual([x["name"] for x in doc["meshes"]],["podstawa","slupek","prawy","lewy"])
   self.assertIn("0.800 × 0.420 × 0.800 m",bounds)
if __name__=="__main__":unittest.main()
