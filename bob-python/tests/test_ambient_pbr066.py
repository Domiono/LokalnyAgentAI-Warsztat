import unittest,tempfile,base64,json
from unittest.mock import patch
from agent import Workspace,Memory
import gui,ambient_pbr066 as a
from ambient_pbr_fixture066 import Q,BAD,fixture,transport,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class Ambient(unittest.TestCase):
 def test_bounded_provider(self):
  raw,png,r=a.run("Concrete034",transport);self.assertEqual(verify(raw,True)["source_zip_sha256"],r["source_zip_sha256"])
  for args in ({"extra":"../evil.jpg"},{"missing":True}):
   meta,raw=fixture(**args)
   with self.assertRaises(ValueError):a.convert(raw,*a.metadata(meta,"Concrete034")[:3])
  for url in ("https://evil.example/get?file=Concrete034_1K-JPG.zip","https://ambientcg.com/get?file=Other.zip","https://ambientcg.com@localhost/get?file=Concrete034_1K-JPG.zip","http://ambientcg.com/get?file=Concrete034_1K-JPG.zip"):
   with self.assertRaises(ValueError):a.provider_path(url,"Concrete034","zip")
  with self.assertRaises(ValueError):a.provider_path("https://acg-download.struffelproductions.com/file/ambientCG-Web/download/Concrete034_abc/Other.zip","Concrete034","zip")
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   m=Memory(":memory:");s=gui.State(Workspace(td),m,NoModel())
   try:
    original=a.run
    with patch.object(a,"run",side_effect=lambda asset:original(asset,transport)):
     res=s.action("chat_send",{"text":Q});self.assertIn("Pobrałem materiał Concrete034",res["answer"]);verify(base64.b64decode(res["model_archive"]),True)
     res=s.action("chat_send",{"text":BAD});self.assertIn("Nie pobrałem potwierdzonego",res["answer"]);self.assertNotIn("model_archive",res)
   finally:m.db.close()
