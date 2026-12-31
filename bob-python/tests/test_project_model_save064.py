import base64,unittest,tempfile,io,zipfile
from pathlib import Path
import gui,project_model_save064 as a
from agent import Workspace,Memory
from glb_tube064 import build,request
from project_model_save_fixture064 import Q,SAVE,SECOND,check
class NoModel:
 def complete(self,*args):raise AssertionError
class SaveModel(unittest.TestCase):
 def test_extract(self):
  raw,m=a.extract(build(request(Q))[0]);self.assertEqual(m["triangles"],192);self.assertEqual(raw[:4],b"glTF")
 def test_zip_hold(self):
  for names in (["../model.glb"],["model.glb","MODEL.GLB"],["model.glb"]):
   b=io.BytesIO()
   with zipfile.ZipFile(b,"w") as z:
    for n in names:z.writestr(n,b"invalid")
   with self.assertRaises((ValueError,KeyError)):a.extract(b.getvalue())
 def test_new_and_case_collision(self):
  with tempfile.TemporaryDirectory() as d:
   raw,_=a.extract(build(request(Q))[0]);a.save(d,"Wlasny.glb",raw)
   with self.assertRaises(FileExistsError):a.save(d,"wlasny.glb",b"different")
   self.assertEqual((Path(d)/"Wlasny.glb").read_bytes(),raw)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(":memory:");s=gui.State(Workspace(d),m,NoModel())
   try:
    self.assertIn(a.BAD,s.action("chat_send",{"text":SAVE})["answer"])
    r=s.action("chat_send",{"text":Q});archive=base64.b64decode(r["model_archive"])
    self.assertIn("Zapisałem model w projekcie jako Wlasny.glb",s.action("chat_send",{"text":SAVE})["answer"])
    raw=(Path(d)/"Wlasny.glb").read_bytes();check(archive,raw)
    s.action("chat_send",{"text":SECOND});self.assertIn("Nie nadpisałem",s.action("chat_send",{"text":SAVE})["answer"]);check(archive,(Path(d)/"Wlasny.glb").read_bytes())
   finally:m.db.close()
