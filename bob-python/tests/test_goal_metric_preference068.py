"""Actual State learning from verified user contrast, not model training."""
import json,tempfile
from pathlib import Path
from unittest.mock import patch
import unittest,test_goal_flow068 as base,goal_metric_preference068 as p
from agent import Workspace
import gui,goal_flow068 as g,natural_read_plan066 as legacy
Q="Sprawdź wielkość Miasto.glb i Miasto2.glb"
CORRECTION="Nie, chodziło mi o rozmiar pliku, nie wymiary"
class GoalPreferenceTests(unittest.TestCase):
 setUp=base.GoalTests.setUp
 tearDown=base.GoalTests.tearDown
 send=base.GoalTests.send
 def test_actual_verified_correction_and_transfer(self):
  self.assertIn("Który wynik",self.send(Q));self.assertEqual(p.load(self.state.chat),"")
  with patch.object(legacy.artifact.glb_summary053,"run",wraps=legacy.artifact.glb_summary053.run) as called:
   a=self.send(CORRECTION);self.assertIn("2/2 ma odczyt",a);self.assertIn("Zapamiętałem ten wybór",a);self.assertEqual(called.call_count,2)
  raw=p.load(self.state.chat);data=json.loads(raw)
  self.assertNotIn("Miasto",raw);self.assertNotIn("rozmiar pliku",raw)
  self.assertEqual(data["rows"][0]["mode"],"metadata")
  for name in ("Wieza.glb","Most.glb"):(self.root/name).write_bytes(base.FILES["Miasto.glb"])
  with patch.object(legacy.artifact.glb_summary053,"run",side_effect=AssertionError("automatic preference use")):
   a=self.send("Sprawdź rozmiar Wieza.glb oraz Most.glb")
   self.assertIn("Proponuję tę opcję",a);self.assertIn("rozmiar zapisanych plików",a);self.assertIn("Który wynik",a)
  # Current choice can differ or decline the recommendation, without overwriting it.
  self.assertIn("Zapomniałem wybory",self.send("Zapomnij wybór pomiaru"))
  self.assertNotIn("Proponuję tę opcję",self.send(Q))
 def test_no_learning_from_unverified_or_plain_selection(self):
  self.send(Q)
  self.assertIn("2/2 ma odczyt",self.send("2"));self.assertEqual(p.load(self.state.chat),"")
  self.send(Q)
  with patch.object(legacy.artifact.glb_summary053,"run",side_effect=ValueError("not verified")):
   a=self.send(CORRECTION);self.assertIn("niepotwierdzonych",a);self.assertNotIn("Zapamiętałem ten wybór",a)
  self.assertEqual(p.load(self.state.chat),"")
 def test_scope_and_expiry(self):
  self.send(Q);self.send(CORRECTION)
  raw=p.load(self.state.chat);project=self.state.chat.project_key();t=p.now()
  self.assertEqual(p.recommend(raw,project,[".glb"],["dimensions","metadata"],t),"metadata")
  self.assertIsNone(p.recommend(raw,project,[".glb",".png"],["dimensions","metadata"],t))
  self.assertIsNone(p.recommend(raw,project,[".glb"],["dimensions"],t))
  self.assertIsNone(p.recommend(raw,project,[".glb"],["metadata"],t+p.TTL+1))
  with tempfile.TemporaryDirectory() as second:
   other=gui.State(Workspace(second),self.m,base.NoModel())
   self.assertNotIn("Proponuję tę opcję",other.action("chat_send",{"text":Q})["answer"])
 def test_locked_contrast(self):
  valid=[("Chodzi mi o liczbę bajtów, a nie rozmiar modelu",None),("Nie chodzi mi o wymiary siatki, tylko o rozmiar pliku na dysku","metadata"),("Chodziło mi o wymiary lokalnych siatek, a nie metadane pliku","dimensions"),
    ("Nie, chodziło mi o wielkość na dysku, nie wymiary modelu","metadata")]
  for q,m in valid:self.assertEqual(p.contrast(q),m,q)
  for q in ["Chodziło mi o rozmiar pliku, nie wymiary, wyślij wynik","Chodziło mi o usunięcie pliku, a nie metadane","Chodzi mi o wymiary, a nie wymiary siatki","Chodzi mi o to, nie wiem","Chodziło mi o metadane, a nie klucz prywatny"]:
   self.assertIsNone(p.contrast(q),q)
 def test_explicit_correction_only_and_no_hidden_actions(self):
  self.send(Q)
  with patch.object(legacy.artifact.glb_summary053,"run",side_effect=AssertionError("mixed correction read")):
   a=self.send("Chodziło mi o metadane, a nie wymiary, wyślij je na GitHub")
   self.assertIn("Wybierz jeden",a)
  self.assertEqual(p.load(self.state.chat),"")
  a=self.send("Chodzi mi o metadane")
  self.assertIn("2/2 ma odczyt",a)
  self.assertEqual(p.load(self.state.chat),"")
 def test_exact_native_fixture_with_sqlite_process_like_restart(self):
  from goal_metric_preference_fixture068 import STEPS,FILES
  from agent import Memory
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(str(root/"journal.sqlite"));state=gui.State(Workspace(root),m,base.NoModel())
   before=None
   try:
    for i,(q,e) in enumerate(STEPS):
     if i==3:
      m.db.close();m=Memory(str(root/"journal.sqlite"));state=gui.State(Workspace(root),m,base.NoModel())
     a=state.action("chat_send",{"text":q})["answer"];self.assertIn(e,a,(i,a))
     r=p.load(state.chat)
     if i==1:before=r
     if i in (2,3,4):self.assertEqual(r,before)
     if i>=5:self.assertEqual(json.loads(r)["rows"],[])
     if i in (6,9):self.assertNotIn("Proponuję tę opcję",a)
     if i==10:self.assertNotIn("Zapamiętałem ten wybór",a)
    self.assertEqual({n:(root/n).read_bytes() for n in FILES},FILES)
   finally:m.db.close()
 def test_confirmed_reverse_correction_replaces_not_accumulates(self):
  from glb_preview_fixture060 import FILES as GOOD
  self.send(Q);self.send(CORRECTION)
  for n in ("A.glb","B.glb"):(self.root/n).write_bytes(GOOD["model.glb"])
  self.assertIn("Proponuję tę opcję",self.send("Sprawdź wielkość A.glb i B.glb"))
  a=self.send("Nie chodzi mi o metadane pliku, tylko o wymiary modelu")
  self.assertIn("2/2 ma odczyt",a);self.assertIn("Zapamiętałem ten wybór",a)
  rows=json.loads(p.load(self.state.chat))["rows"]
  self.assertEqual(len(rows),1);self.assertEqual(rows[0]["mode"],"dimensions")
  with patch.object(legacy.artifact.glb_bounds059,"run",side_effect=AssertionError("automatic preference use")):
   a=self.send(Q);self.assertIn("poprzednim razem doprecyzowałeś: wymiary lokalnych siatek",a)
