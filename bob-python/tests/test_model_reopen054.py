import unittest,tempfile,io,zipfile,json,base64
from agent import Workspace,Memory
from gui import State
from model_reopen054 import requested
from test_photo_reopen054 import png_fixture,NoModel
def fixture(flag=True):
 png=png_fixture();b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  for name,data in {"preview.png":png,"model.glb":b"glTF"+b"0"*20,"model.blend":b"BLENDER"+b"0"*20,"report.json":b"{}","validated.json":json.dumps({"glb_verified":flag}).encode()}.items():z.writestr(name,data)
 return png,b.getvalue()
class Reopen(unittest.TestCase):
 def test_archive_ref(self):
  with tempfile.TemporaryDirectory() as d:
   s=State(Workspace(d),Memory(":memory:"),NoModel());png,data=fixture()
   s.chat.add("assistant","model",png,"https://github.com/example/work/actions/runs/99",data)
   s.chat.add("assistant","photo",png,"https://github.com/example/work/actions/runs/100")
   result=s.chat.send("Pokaż ostatni zapisany model 3D");last=result["history"][-1]
   self.assertTrue(last["has_archive"]);self.assertEqual(base64.b64decode(s.chat.media(last["media_id"])["archive"]),data)
   self.assertEqual(s.chat.db.execute("SELECT COUNT(*) FROM chat_media WHERE archive IS NOT NULL").fetchone()[0],1)
   self.assertTrue(requested("Otwórz ostatni model 3D"))
 def test_held(self):
  with tempfile.TemporaryDirectory() as d:
   s=State(Workspace(d),Memory(":memory:"),NoModel());png,data=fixture(False)
   s.chat.add("assistant","bad model",png,"https://github.com/example/work/actions/runs/99",data)
   self.assertIn("Nie ma zachowanego",s.chat.send("Pokaż ostatni model 3D")["answer"])
