import copy,tempfile,unittest,base64,math
from pathlib import Path
from sketch_parts060 import build,request as part_request
from sketch_rotate061 import request,rotated,difference,BAD
from local_blender059 import revision
from sketch_preview059 import latest
from test_sketch_glb060 import verify
from test_photo_reopen054 import NoModel
from gui import State
from agent import Workspace,Memory
START="Zbuduj szkic 3D z bryły box podstawa 80x80x2 cm"
ADD="Dodaj do szkicu 3D box deska 30x10x5 cm na części podstawa"
R="Obróć część deska szkicu 3D o 45 stopni wokół pionu"
class TestRotate(unittest.TestCase):
 def base(self):return build(part_request(ADD),build(part_request(START)))
 def test_policy(self):
  a=self.base();old=copy.deepcopy(a);b=rotated(a,"deska",45)
  self.assertEqual(a,old);self.assertEqual(a["parts"][0],b["parts"][0]);self.assertEqual(b["parts"][1]["rotation"],[0,0,45]);self.assertEqual(a["parts"][1]["position"],b["parts"][1]["position"])
  self.assertEqual(difference(a,b),"Obrócono część deska wokół pionu: 0° → 45°.")
  for name,angle in (("podstawa",45),("deska",0),("deska",181),("unknown",45)):
   with self.assertRaises(ValueError):rotated(a,name,angle)
  small=build(part_request(ADD),build(part_request(START.replace("80x80","30x10"))))
  with self.assertRaises(ValueError):rotated(small,"deska",45)
  self.assertEqual(request(R),("deska","45"));self.assertIsNone(request("Obróć plik"))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   s=State(Workspace(td),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close);s.creative.root=Path(td)/"jobs"
   for cmd in (START,ADD):s.chat.send(cmd)
   before=revision(latest(s.chat.db));self.assertIn("Nie obróciłem części",s.chat.send("Obróć część podstawa szkicu 3D o 45 stopni")["answer"])
   self.assertEqual(revision(latest(s.chat.db)),before)
   self.assertIn("Obrócono część deska",s.chat.send(R)["answer"]);last=revision(latest(s.chat.db))
   self.assertIn("0° → 45°",s.chat.send("Porównaj szkic 3D z poprzednią wersją")["answer"])
   self.assertIn("Cofnąłem",s.chat.send("Cofnij zmianę szkicu 3D")["answer"]);self.assertEqual(revision(latest(s.chat.db)),before)
   self.assertIn("Ponowiłem",s.chat.send("Ponów zmianę szkicu 3D")["answer"]);self.assertEqual(revision(latest(s.chat.db)),last)
   job=s.chat.history()[-1]["local_blender"]["job_id"];raw=base64.b64decode(s.action("chat_sketch_glb",{"job_id":job})["data"]);doc,_=verify(raw)
   m=doc["meshes"][1];a=doc["accessors"][m["primitives"][0]["attributes"]["POSITION"]]
   self.assertEqual(m["name"],"deska");self.assertAlmostEqual(a["max"][0]-a["min"][0],.4/math.sqrt(2),places=6);self.assertAlmostEqual(a["max"][2]-a["min"][2],.4/math.sqrt(2),places=6)
   self.assertAlmostEqual(a["min"][1],.02,places=6);self.assertAlmostEqual(a["max"][1],.07,places=6)
if __name__=="__main__":unittest.main()
