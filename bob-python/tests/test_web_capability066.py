import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui,public_web,web_search,web_capability066 as w
from agent import Workspace,Memory
from web_capability_fixture066 import *
class NoModel:
 def complete(self,*arg):raise AssertionError("Unexpected inference")
 def write_text(self,*arg):raise AssertionError("Unexpected inference")
class Capability(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_actual_screenshot_and_natural_variants(self):
  with patch.object(public_web,"read_url",side_effect=AssertionError("No auto network")),patch.object(web_search,"search",side_effect=AssertionError("No auto network")):
   for q in QUESTIONS:
    cmd=w.request(q)
    with self.subTest(q=q):
     answer=self.send(q);self.assertEqual(w.TOPIC,answer) if cmd=="topic" else self.assertIn(w.BASE,answer)
     if cmd=="dissent":self.assertIn(w.CORRECT,answer)
  self.assertEqual(list(self.root.iterdir()),[])
 def test_legacy_unanchored_false_answer_recovered(self):
  self.state.chat.add("user",QUESTIONS[0]);self.state.chat.add("assistant","Nie mogę przeszukiwać internetu.") # prior legacy model output fixture
  self.assertIn(w.CORRECT,self.send(QUESTIONS[1]));self.assertIn(w.BASE,self.send("Mylisz się"))
 def test_source_state_success_and_failure(self):
  with patch.object(public_web,"read_url",side_effect=read) as mockread,patch.object(web_search,"search",side_effect=AssertionError("unexpected search")):
   self.assertIn("Odczytałem publiczną stronę",self.send(READ))
   self.assertIn(w.OK,self.send(QUESTIONS[0]))
   self.assertIn(w.OK,self.send(QUESTIONS[1]))
   self.assertIn("Nie udało się odczytać",self.send(FAILED))
   self.assertIn(w.FAIL,self.send(QUESTIONS[0]))
   self.assertIn(w.FAIL,self.send(QUESTIONS[1]))
   self.assertEqual([x.args[0] for x in mockread.call_args_list],[URL,FAIL_URL])
 def test_explicit_requests_or_unrelated_disagreement_not_intercepted(self):
  for q in ("Przeszukaj internet o Blenderze","Czy możesz przeszukiwać internet w poszukiwaniu cen?","Nie przeszukuj internetu","Napisz bajkę o internecie","Nie możesz przeszukiwać internetu"):
   self.assertIsNone(w.request(q),q)
  self.assertFalse(w.relevant(self.state.chat,None))
