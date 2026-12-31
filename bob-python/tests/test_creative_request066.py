import os,tempfile,unittest
from unittest.mock import patch
from pathlib import Path
import gui,creative_intent as c,creative_request066 as r,template_preset
from agent import Workspace,Memory
from creative_request_fixture066 import QUESTIONS,AMBIGUOUS,DEFERRED,AMBIGUOUS_SHARED
class NoModel:
 def complete(self,*arg):raise AssertionError("deterministic creative request called model")
class Creative(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)/"project";self.root.mkdir()
  self.env=patch.dict(os.environ,{"HOME":self.t.name,"USERPROFILE":self.t.name});self.env.start()
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.env.stop();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_distinct_actual_local_creative_requests(self):
  for q,expected,kind in QUESTIONS:
   with self.subTest(q=q):
    self.assertIn(expected,self.send(q));a=self.state.chat.last_anchor()
    self.assertEqual(a["kind"],kind)
    self.assertEqual(self.state.chat.history()[-2]["content"],q)
    self.assertIsNone(self.state.chat.flow)
  self.assertFalse(list(self.root.iterdir()))
 def test_mixed_and_deferred_guard(self):
  for items,expected in ((AMBIGUOUS,r.MULTI),(DEFERRED,r.HOLD)):
   for q in items:
    with self.subTest(q=q):
     self.assertEqual(self.send(q),expected)
     self.assertIsNone(self.state.chat.flow);self.assertIsNone(self.state.chat.last_anchor())
     self.assertFalse(list(self.root.iterdir()));self.assertFalse(self.state.w.pending)
  for q in AMBIGUOUS_SHARED:
   self.assertIn("Dwa możliwe rezultaty z tego samego opisu",self.send(q))
   self.assertEqual(self.state.chat.last_anchor()["kind"],"creative_choice066")
   self.assertIsNone(self.state.chat.flow)
   self.assertFalse(list(self.root.iterdir()))
 def test_preserve_constituents_and_nonrequests(self):
  for q,kind in (
   ("Zrób mi model 3D krzesła z teksturą drewna","model3d"),
   ("Zrób zdjęcie modelu 3D krzesła","image_real"),
   ("Zrób zdjęcie lasu bez GitHuba i nie publikuj","image_real"),
   ("Nie chciałbym zdjęcia domu",None),
   ("Chcę zobaczyć zdjęcie domu",None),
   ("Chcę wiedzieć czy zrobisz zdjęcie domu",None),
   ("Czy potrafisz wygenerować zdjęcie domu?",None),
   ("Mam model 3D krzesła",None),
  ):
   with self.subTest(q=q):self.assertEqual(c.explicit_creative(q),kind)
  self.assertIsNotNone(template_preset.parse("Potrzebuję prostego modelu 3D krzesła lokalnie"))
