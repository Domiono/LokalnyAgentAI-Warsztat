"""Actual goal→evidence→local review only; never guess values."""
import unittest,tempfile,json
from pathlib import Path
from unittest.mock import patch
import gui,goal_repair_follow068 as repair,goal_flow068 as flow
from agent import Workspace,Memory
from measurement_follow_fixture067 import FILES
class NoModel:
 def complete(self,*arg):raise AssertionError("no model authority")
class FollowRepair(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  (self.root/"Dane.csv").write_bytes(FILES["Dane.csv"])
  self.original=b'{"limit": 1, "limit": 1, "size": 8}\r\n'
  (self.root/"Config.json").write_bytes(self.original)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,q):
  with patch("research.run",side_effect=AssertionError("no network")):return self.state.action("chat_send",{"text":q})["answer"]
 def goal(self):self.assertIn("2/2 ma odczyt",self.send("Sprawdź Dane.csv i Config.json"))
 def test_actual_natural_conclusion_then_review_and_approval(self):
  self.goal();self.assertIn("powtórzone klucze JSON: 1",self.send("Co z tego wynika?"))
  with patch.object(repair,"read_bytes",side_effect=AssertionError("offer must not read")):
   self.assertIn("Mogę sprawdzić",self.send("Co możesz zrobić z tym błędem?"))
  self.assertIn("Przygotowałem lokalną propozycję",self.send("No to popraw"))
  self.assertEqual((self.root/"Config.json").read_bytes(),self.original)
  self.assertEqual(len(self.state.w.pending),1);key,row=next(iter(self.state.w.pending.items()))
  self.assertEqual(row["path"],"Config.json");self.assertIn(repair.MARKER,row)
  self.assertEqual(json.loads(row["text"]),json.loads(self.original));self.assertEqual(row["text"].count('"limit"'),1)
  self.state.action("apply",{"id":key})
  self.assertEqual((self.root/"Config.json").read_bytes(),row["text"].encode())
 def test_conflicting_values_no_guess(self):
  raw=b'{"limit": 1,"limit": 2}';(self.root/"Config.json").write_bytes(raw);self.goal()
  self.assertIn("Nie wiem, którą wartość zachować",self.send("Spróbuj to naprawić"))
  self.assertFalse(self.state.w.pending);self.assertEqual((self.root/"Config.json").read_bytes(),raw)
 def test_ambiguous_real_choices_and_selection(self):
  (self.root/"Drugi.json").write_bytes(b'{"z": 2,"z": 2}')
  self.assertIn("2/2 ma odczyt",self.send("Sprawdź Config.json i Drugi.json"))
  with patch.object(repair,"read_bytes",side_effect=AssertionError("ambiguous read")):
   r=self.send("Popraw to");self.assertIn("1. Config.json",r);self.assertIn("2. Drugi.json",r)
  self.assertIn("aktualny Drugi.json",self.send("2"));self.assertEqual(next(iter(self.state.w.pending.values()))["path"],"Drugi.json")
  self.assertEqual((self.root/"Config.json").read_bytes(),self.original)
 def test_offer_number_routes_without_second_question(self):
  self.goal()
  with patch.object(repair,"read_bytes",side_effect=AssertionError("offer no read")):self.assertIn("1. Config.json",self.send("Co można zrobić z tym błędem?"))
  self.assertIn("Przygotowałem lokalną propozycję",self.send("1"))
  self.assertEqual((self.root/"Config.json").read_bytes(),self.original)
 def test_neutral_safe_proposal_phrase(self):
  self.goal();self.assertIn("Przygotowałem lokalną propozycję",self.send("Przygotuj propozycję poprawki bez zapisu"))
  self.assertEqual((self.root/"Config.json").read_bytes(),self.original)
  self.assertEqual(len(self.state.w.pending),1)
 def test_scope_and_current_result_drift(self):
  self.goal();(self.root/"Config.json").write_bytes(b'{"limit": 9}')
  self.assertIn("Aktualny wynik różni się",self.send("No to popraw"));self.assertFalse(self.state.w.pending)
 def test_stale_approval_does_not_apply(self):
  self.goal();self.assertIn("propozycję",self.send("Napraw to"));key=next(iter(self.state.w.pending))
  raw=b'{"limit": 9,"limit": 9}';(self.root/"Config.json").write_bytes(raw)
  with self.assertRaises((ValueError,RuntimeError)):self.state.action("apply",{"id":key})
  self.assertEqual((self.root/"Config.json").read_bytes(),raw)
 def test_local_only_remote_and_tampered_proposal(self):
  self.goal();self.assertIn("propozycję",self.send("Popraw to"));key,row=next(iter(self.state.w.pending.items()))
  class ForbiddenRepo:
   def plan_file(self,*args):raise AssertionError("no remote plan")
  self.state.repo=ForbiddenRepo()
  with self.assertRaisesRegex(ValueError,"lokalnej weryfikacji"):self.state.action("gh_plan_file",{"id":key})
  row["text"]='{"limit": 99}'
  with self.assertRaisesRegex(ValueError,"Aktualny wynik"):self.state.action("apply",{"id":key})
  self.assertEqual((self.root/"Config.json").read_bytes(),self.original)
 def test_mixed_and_partial_never_read_or_propose(self):
  self.goal()
  with patch.object(repair,"read_bytes",side_effect=AssertionError("mixed read")):
   for q in ("No to popraw i wyślij na GitHub","No to popraw, wyślij na GitHub","Popraw to, zapisz","Napraw to; wyślij","Napraw to; potem zapisz","Popraw to i usuń oryginał","No to popraw i skopiuj plik","Popraw to w pliku inny.json"):
    self.assertIn("Nie wykonuję połączonej",self.send(q),q)
   self.assertIsNone(repair.request("Popraw zdjęcie kota",{}))
  (self.root/"Broken.png").write_bytes(b"bad")
  self.assertIn("1/2 ma odczyt",self.send("Sprawdź Config.json i Broken.png"))
  with patch.object(repair,"read_bytes",side_effect=AssertionError("partial read")):
   self.assertIn("niepotwierdzone kroki",self.send("No to popraw"))
  self.assertFalse(self.state.w.pending)
if __name__=="__main__":unittest.main()
