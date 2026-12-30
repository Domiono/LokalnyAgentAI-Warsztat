import copy,tempfile,unittest,base64
from pathlib import Path
from creative_recipe import validate_recipe
from sketch_parts060 import build,request as part_request
from sketch_clone061 import cloned,request,BAD
from local_blender059 import current,revision
from sketch_preview059 import latest
from test_sketch_glb060 import verify
from test_photo_reopen054 import NoModel
from gui import State
from agent import Workspace,Memory
START="Zbuduj szkic 3D z bryły box podstawa 80x80x2 cm"
ADD="Dodaj do szkicu 3D walec slupek 10x10x40 cm na części podstawa"
RIGHT="Powiel część slupek szkicu 3D jako prawy 20 cm w prawo"
LEFT="Skopiuj część slupek szkicu 3D jako lewy 20 cm w lewo"
class TestClone(unittest.TestCase):
 def test_policy(self):
  before=build(part_request(ADD),build(part_request(START)));old=copy.deepcopy(before)
  a=cloned(before,"slupek","prawy",.2,"w prawo");b=cloned(a,"slupek","lewy",.2,"w lewo")
  self.assertEqual(before,old);self.assertEqual(b["parts"][:2],old["parts"]);self.assertEqual(b["materials"],old["materials"])
  self.assertEqual(b["parts"][2]["position"],[.2,*before["parts"][1]["position"][1:]]);self.assertEqual(b["parts"][3]["position"],[-.2,*before["parts"][1]["position"][1:]])
  for args in (("slupek","zly",.05,"w prawo"),("slupek","zly",.5,"w prawo"),("slupek","prawy",.2,"w lewo"),("missing","nowy",.2,"w lewo")):
   with self.assertRaises(ValueError):cloned(a,*args)
  self.assertEqual(request(RIGHT),("slupek","prawy","20","cm","w prawo"))
  self.assertIsNone(request("Skopiuj plik"))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   s=State(Workspace(td),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close);s.creative.root=Path(td)/"jobs"
   for cmd in (START,ADD,RIGHT,LEFT):s.chat.send(cmd)
   anchor=latest(s.chat.db);draft=current(s.chat,anchor);last=revision(anchor)
   self.assertEqual(len(draft["recipe"]["parts"]),4)
   self.assertEqual(s.chat.send("Powiel część slupek szkicu 3D jako zly 5 cm w prawo")["answer"],BAD)
   self.assertEqual(revision(latest(s.chat.db)),last)
   self.assertIn("Cofnąłem",s.chat.send("Cofnij zmianę szkicu 3D")["answer"])
   self.assertIn("Ponowiłem",s.chat.send("Ponów zmianę szkicu 3D")["answer"])
   self.assertEqual(revision(latest(s.chat.db)),last)
   job=s.chat.history()[-1]["local_blender"]["job_id"];raw=base64.b64decode(s.action("chat_sketch_glb",{"job_id":job})["data"]);doc,bounds=verify(raw)
   self.assertEqual([x["name"] for x in doc["meshes"]],["podstawa","slupek","prawy","lewy"])
   self.assertIn("0.800 × 0.420 × 0.800 m",bounds)
if __name__=="__main__":unittest.main()
