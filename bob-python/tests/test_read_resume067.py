import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui,read_resume067 as r,natural_read_plan066 as plan
from agent import Workspace,Memory
from natural_read_plan_fixture066 import FILES
class NoModel:
 def complete(self,*arg):raise AssertionError
class Resume(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_resume_exact_plan_and_later_execute_only_requested_step(self):
  q="Najpierw podsumuj kolumnę Cena w pliku Dane.csv, potem w pliku Drugi.csv"
  first=self.send(q);self.send("I jak idzie?");self.send("Oblicz 1+2")
  with patch.object(plan.old.csv_stats054,'run',side_effect=AssertionError):
   self.assertEqual(self.send("Wróć do ostatniego planu odczytów"),r.RESTORED+first)
  self.assertIn("Suma: 16",self.send("Powtórz krok 2"))
 def test_multiple_read_list_select_legacy_follow(self):
  first=self.send("Podsumuj kolumnę Cena w pliku Dane.csv")
  self.send("Jakie wymiary ma Obraz.png?")
  self.send("I jak idzie?")
  self.send("Możesz przeszukiwać internet")
  with patch.object(plan.artifact.png_info052,'run',side_effect=AssertionError),patch.object(plan.old.csv_stats054,'run',side_effect=AssertionError):
   listing=self.send("Pokaż ostatnie lokalne odczyty");self.assertIn("2. Odczyt pliku Dane.csv",listing)
   self.assertEqual(self.send("Wróć do odczytu 2"),r.RESTORED+first)
  self.assertIn("Suma: 16",self.send("A w pliku Drugi.csv?"))
 def test_metric_restore_no_reread(self):
  first=self.send("Jakie wymiary ma Obraz.png?");self.send("Oblicz 2+3")
  with patch.object(plan.artifact.png_info052,'run',side_effect=AssertionError):
   self.assertEqual(self.send("Wróć do ostatniego pomiaru"),r.RESTORED+first)
  self.assertIn("PNG: 320",self.send("A w pliku Obraz.png?"))
 def test_reset_and_stale_list(self):
  self.assertEqual(self.send("Wróć do ostatniego odczytu"),r.MISSING)
  self.send("Jakie wymiary ma Obraz.png?");self.send("Pokaż ostatnie lokalne odczyty")
  self.send("Oblicz 1+2");self.assertEqual(self.send("Wróć do odczytu 1"),r.PICK)
  self.state.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
  self.assertEqual(self.send("Wróć do ostatniego odczytu"),r.MISSING)
