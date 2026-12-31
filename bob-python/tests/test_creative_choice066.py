import os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui,creative_choice066 as c,creative_request066 as r
from agent import Workspace,Memory
from creative_choice_fixture066 import SHARED,IMAGE,MATERIAL,UNKNOWN,INDEPENDENT,FILENAME
class NoModel:
 def complete(self,*arg):raise AssertionError("choice must be local deterministic")
class Choice(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)/"project";self.root.mkdir()
  self.env=patch.dict(os.environ,{"HOME":self.t.name,"USERPROFILE":self.t.name});self.env.start()
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.env.stop();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_local_output_choice_actual_three_types(self):
  self.assertIn("1. obraz, 2. model 3D",self.send(SHARED))
  self.assertIsNone(self.state.chat.flow)
  self.assertIn("Krzesło 3D z oparciem",self.send("model 3D"))
  from local_blender059 import current
  self.assertEqual(current(self.state.chat,self.state.chat.last_anchor())["recipe"]["name"],"chair")
  self.assertEqual(self.state.chat.history()[-2]["content"],"model 3D")
  self.assertIn("1. obraz, 2. model 3D",self.send(IMAGE))
  self.assertIn("Przygotowałem lokalny opis obrazu",self.send("1"))
  self.assertIn("ławki",self.state.chat.last_anchor()["recipe"]["prompt"])
  self.assertIn("1. tekstura PBR, 2. obraz",self.send(MATERIAL))
  self.assertIn("Najpierw wybierz jeden rezultat",self.send("oba"))
  self.assertIn("beton” 256×256",self.send("tekstura"))
  self.assertEqual(self.state.chat.last_anchor()["kind"],"material")
  self.assertFalse(list(self.root.iterdir()));self.assertIsNone(self.state.chat.flow)
 def test_unsupported_stays_anchored_and_retry(self):
  self.send(UNKNOWN);self.assertEqual(self.send("model"),c.UNSUPPORTED)
  self.assertEqual(self.state.chat.last_anchor()["kind"],"creative_choice066")
  self.assertIn("Przygotowałem lokalny opis obrazu",self.send("obraz"))
 def test_source_discriminators_and_no_guess(self):
  for q in (INDEPENDENT,FILENAME,"Zrób obraz albo model 3D krzesła przez GitHub","Zrób zdjęcie albo model 3D krzesła w Z-Image","Zrób zdjęcie albo model 3D krzesła i usuń plik","Zrób zdjęcie domu i model 3D albo teksturę auta","Zrób zdjęcie albo model 3D krzesła i obraz domu"):
   with self.subTest(q=q):
    self.assertIsNone(c.parse(q))
    self.assertEqual(self.send(q),r.MULTI)
    self.assertIsNone(self.state.chat.last_anchor())
  self.assertFalse(list(self.root.iterdir()))
 def test_reset_expired_context_held(self):
  self.send(SHARED)
  self.state.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
  self.assertEqual(self.send("model 3D"),c.HOLD)
  self.assertIsNone(self.state.chat.flow)
