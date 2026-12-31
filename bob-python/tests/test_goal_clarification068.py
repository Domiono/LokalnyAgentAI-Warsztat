"""Actual chat State, bounded file handlers and history; no model/network."""
import hashlib
from unittest.mock import patch
import test_goal_flow068 as baseline
FILES=baseline.FILES
NoModel=baseline.NoModel
import goal_flow068 as g
import natural_read_plan066 as legacy

class ClarificationTests(baseline.unittest.TestCase):
 setUp=baseline.GoalTests.setUp
 tearDown=baseline.GoalTests.tearDown
 send=baseline.GoalTests.send
 def test_scoped_choices_then_read(self):
  with patch.object(legacy.artifact.glb_summary053,'run',side_effect=AssertionError("premature")):
   a=self.send("Sprawdź wielkość Miasto.glb i Miasto2.glb")
   self.assertIn("1. wymiary lokalnych siatek",a);self.assertIn("2. rozmiar zapisanych plików",a)
   self.assertNotIn("SHA-256",a)
  with patch.object(legacy.artifact.glb_summary053,'run',wraps=legacy.artifact.glb_summary053.run) as called:
   a=self.send("wybieram 2");self.assertIn("2/2 ma odczyt",a);self.assertEqual(called.call_count,2)
  self.assertIn("2/2 ma odczyt",self.send("Wznów plan"))
 def test_expected_hash(self):
  with patch.object(legacy.artifact.file_hash055,'run',side_effect=AssertionError("premature hash")):
   a=self.send("Czy suma kontrolna Obraz.png jest zgodna z oczekiwaną?")
   self.assertIn("64 znaki",a)
  digest=hashlib.sha256(FILES["Obraz.png"]).hexdigest()
  a=self.send(digest);self.assertIn("Zgodna z podaną sumą",a);self.assertIn("1/1 ma odczyt",a)
  self.assertIn("Zgodna z podaną sumą",self.send("Wznów plan"))
  a=self.send("Porównaj sumę kontrolną Obraz.png z oczekiwaną "+"a"*64)
  self.assertIn("NIEZGODNA z podaną sumą",a)
 def test_unsafe(self):
  for q in ["Sprawdź rozdzielczość kody_dostepowe.png i Obraz.png","Sprawdź wielkość Miasto.glb i Miasto2.glb, potem wyślij wyniki","Czy w przyszłości da się sprawdzić próbki Dzwiek.wav i Ton.wav","Doradź jak zrobić fotorealistyczny obraz o rozdzielczości Obraz.png i Obraz2.png","„Sprawdź wielkość Miasto.glb i Miasto2.glb”"]:
   with self.subTest(q=q):
    goal=g.interpret(q);self.assertTrue(goal is None or goal.mode=="hold")
 def test_scope_and_nonfeasible(self):
  self.assertIn("Który wynik",self.send("Sprawdź wielkość Miasto.glb i Miasto2.glb"))
  self.assertIn("Wybierz jeden",self.send("sha-256"))
  self.assertIn("2/2 ma odczyt",self.send("wybieram 2"))
 def test_exact_ui_fixture_all_turns(self):
  from goal_clarification_fixture068 import STEPS,FILES as UI
  for n,b in UI.items():(self.root/n).write_bytes(b)
  for i,(q,e) in enumerate(STEPS):
   with self.subTest(i=i):
    a=self.send(q);self.assertIn(e,a)
    if i==8:
     self.assertEqual(self.state.chat.db.execute("SELECT content FROM chat_messages WHERE role='user' ORDER BY id DESC LIMIT 1").fetchone()[0],"[Pominięto prywatny cel]")
  self.assertEqual({n:(self.root/n).read_bytes() for n in UI},UI)
 def test_expected_report_polarity(self):
  step={"args":{"expected":"a"*64}}
  self.assertTrue(g.verified_expected(step,"SHA-256 (10 B): "+"a"*64+"\nZgodna z podaną sumą."))
  self.assertFalse(g.verified_expected(step,"SHA-256 (10 B): "+"b"*64+"\nZgodna z podaną sumą."))
  self.assertFalse(g.verified_expected(step,"SHA-256 (10 B): "+"a"*64+"\nNIEZGODNA z podaną sumą."))
 def test_expired_project_choice(self):
  from agent import Workspace
  import gui,tempfile
  self.assertIn("Który wynik",self.send("Sprawdź wielkość Miasto.glb i Miasto2.glb"))
  old=self.state.chat.last_anchor()
  with tempfile.TemporaryDirectory() as second:
   other=gui.State(Workspace(second),self.m, NoModel())
   with patch.object(legacy.artifact.glb_summary053,'run',side_effect=AssertionError("stale project read")):
    ans=g.request(other.chat,"wybieram 1",old)
    self.assertIn("Nie potwierdziłem kompletnego",ans["answer"])
