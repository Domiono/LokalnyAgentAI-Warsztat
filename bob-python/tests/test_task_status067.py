import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui,task_status067 as s
from agent import Workspace,Memory
from natural_read_plan_fixture066 import FILES
class NoModel:
 def complete(self,*arg):raise AssertionError
class Status(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_local_idle_and_read_follow(self):
  self.assertIn(s.IDLE,self.send("I jak idzie?"))
  self.send("Podsumuj kolumnę Cena w pliku Dane.csv")
  self.assertIn("Ostatni wynik lokalnego narzędzia",self.send("Jak idzie?"))
  self.assertIn("Suma: 16",self.send("A w pliku Drugi.csv?"))
  self.send("Jakie wymiary ma Obraz.png?")
  self.assertIn("Ostatni wynik lokalnego narzędzia",self.send("Na czym stoimy?"))
  self.assertIn("PNG: 320",self.send("A w pliku Obraz.png?"))
 def test_plan_and_calculator_status_preserves_context(self):
  self.send("Najpierw podsumuj kolumnę Cena w pliku Dane.csv, potem w pliku Drugi.csv")
  self.assertIn("2 kroków",self.send("Co już zrobiłeś?"))
  self.assertIn("Suma: 16",self.send("Powtórz krok 2"))
  self.send("Oblicz 1/3")
  self.assertIn("Ostatnie obliczenie",self.send("Jak postępy?"))
  self.assertIn("= 1.",self.send("Pomnóż wynik razy 3"))
 def test_pending_exact(self):
  original=(self.root/"Config.json").read_bytes()
  # Existing deterministic review-and-propose route requires a duplicate with equal value.
  (self.root/"Config.json").write_bytes(b'{"x":1,"x":1}')
  q="Najpierw sprawdź plik Config.json, potem zaproponuj poprawkę"
  self.send(q)
  if not self.state.w.pending:self.fail("fixture must stage actual local proposal")
  self.assertIn("Poprawka: Config.json",self.send("I jak idzie?"))
  self.assertTrue(self.state.w.pending)
  self.assertEqual((self.root/"Config.json").read_bytes(),b'{"x":1,"x":1}')
  self.assertIn("Odrzuciłem",self.send("Odrzuć poprawkę"))
 def test_model_status_preserves_exact_archive(self):
  from glb_tube_fixture064 import Q
  self.send(Q)
  self.assertIn("Potwierdzone teraz: archiwum",self.send("I jak idzie?"))
  self.assertIn("Liczba trójkątów: 192.",self.send("Ile ma trójkątów?"))
  self.assertIn("Potwierdzone teraz: archiwum",self.send("Na czym stoimy?"))
  self.assertIn("105.00 × 10.00 × 85.00 cm",self.send("Jakie ma wymiary?"))
 def test_text_status_and_resume(self):
  self.send("Tekst do redakcji: Ala ma kota.")
  self.assertIn("Ostatni tekst jest zachowany",self.send("Czy pracujesz?"))
  self.assertEqual(self.send("Wróć do ostatniego tekstu"),"Ala ma kota.")
