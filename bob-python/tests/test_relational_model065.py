import unittest,tempfile
from unittest.mock import patch
import relational_model065 as a
from relational_model_fixture065 import Q,BAD,verify
from agent import Workspace,Memory
import gui
class NoModel:
 def complete(self,*args):raise AssertionError("Unexpected inference")
class TestRelationalModel(unittest.TestCase):
 def test_original_geometry(self):
  r,png,archive,report=a.build(a.request(Q));self.assertEqual(verify(archive),r)
 def test_invalid_no_overlap(self):
  for q in (BAD,Q.replace("stopien","kolumna"),Q.replace("czesci kolumna","czesci brak"),Q.replace("50x40x5","0x50x4"),Q.replace("przed czesci podstawa","przed czesci kolumna"),Q.replace("przed czesci podstawa","na ziemi")):
   with self.subTest(q=q):
    with self.assertRaises((ValueError,TypeError)):a.build(a.request(q))
 def test_actual_dispatch_and_previous(self):
  with tempfile.TemporaryDirectory() as d:
   from pathlib import Path
   from creative_recipe import CreativeJobs
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel());state.creative=CreativeJobs(Path(d)/"creative")
   import web_search,public_web
   with patch.object(web_search,"search",side_effect=AssertionError("unexpected network")),patch.object(public_web,"read_url",side_effect=AssertionError("unexpected read")):
    import base64
    result=state.action("chat_send",{"text":Q});self.assertIn("4 części",result["answer"]);verify(base64.b64decode(result["model_archive"]))
    res=state.action("chat_send",{"text":BAD});self.assertIn("Nie utworzyłem szkicu",res["answer"]);self.assertNotIn("model_archive",res)
    self.assertEqual(len(list((Path(d)/"creative").glob("*/recipe.json"))),1)
   mem.db.close()
 def test_neutral_route(self):
  self.assertIsNone(a.request("Czy możesz tworzyć modele 3D?"))
