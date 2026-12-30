import copy,tempfile,unittest,base64
from pathlib import Path
from sketch_parts060 import build,request as part_request
from sketch_corners061 import request,arranged,difference,BAD
from local_blender059 import revision
from sketch_preview059 import latest
from test_sketch_glb060 import verify
from test_photo_reopen054 import NoModel
from gui import State
from agent import Workspace,Memory
from test_sketch_clone061 import START,ADD
Q="Rozstaw część slupek szkicu 3D w czterech narożnikach części podstawa z marginesem 5 cm"
class TestCorners(unittest.TestCase):
 def base(self):return build(part_request(ADD),build(part_request(START)))
 def test_policy(self):
  a=self.base();old=copy.deepcopy(a);b=arranged(a,"slupek","podstawa",.05)
  self.assertEqual(a,old);self.assertEqual(b["parts"][0],a["parts"][0]);self.assertEqual([x["name"] for x in b["parts"]],["podstawa","slupek","slupek_2","slupek_3","slupek_4"])
  for p,(x,y) in zip(b["parts"][1:],((-.3,-.3),(.3,-.3),(-.3,.3),(.3,.3))):
   self.assertAlmostEqual(p["position"][0],x);self.assertAlmostEqual(p["position"][1],y);self.assertEqual(p["material"],a["parts"][1]["material"])
  self.assertEqual(difference(a,b),"Rozstawiono część slupek w czterech narożnikach podstawa, margines 5 cm.")
  for args in (("slupek","podstawa",.4),("podstawa","podstawa",.05),("unknown","podstawa",.05)):
   with self.assertRaises(ValueError):arranged(a,*args)
  self.assertEqual(request(Q),("slupek","podstawa","5","cm"))
 def test_actual_route(self):
  with tempfile.TemporaryDirectory() as td:
   s=State(Workspace(td),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close);s.creative.root=Path(td)/"jobs"
   for cmd in (START,ADD):s.chat.send(cmd)
   before=revision(latest(s.chat.db));self.assertIn("Nie rozstawiłem",s.chat.send(Q.replace("5 cm","40 cm"))["answer"])
   self.assertEqual(revision(latest(s.chat.db)),before)
   self.assertIn("Rozstawiono część slupek",s.chat.send(Q)["answer"]);last=revision(latest(s.chat.db))
   self.assertIn("margines 5 cm",s.chat.send("Porównaj szkic 3D z poprzednią wersją")["answer"])
   self.assertIn("Cofnąłem",s.chat.send("Cofnij zmianę szkicu 3D")["answer"]);self.assertEqual(revision(latest(s.chat.db)),before)
   self.assertIn("Ponowiłem",s.chat.send("Ponów zmianę szkicu 3D")["answer"]);self.assertEqual(revision(latest(s.chat.db)),last)
   job=s.chat.history()[-1]["local_blender"]["job_id"];raw=base64.b64decode(s.action("chat_sketch_glb",{"job_id":job})["data"]);doc,_=verify(raw)
   self.assertEqual([x["name"] for x in doc["meshes"]],["podstawa","slupek","slupek_2","slupek_3","slupek_4"])
if __name__=="__main__":unittest.main()
