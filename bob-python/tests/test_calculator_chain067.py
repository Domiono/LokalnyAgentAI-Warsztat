import tempfile,unittest
import gui,chat_calculator065 as c
from agent import Workspace,Memory
class NoModel:
 def complete(self,*arg):raise AssertionError
class Chain(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.m=Memory(":memory:");self.state=gui.State(Workspace(self.t.name),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_exact_chain(self):
  self.assertIn("1/3",self.send("Oblicz 1/3"))
  self.assertIn("= 1.",self.send("Pomnóż wynik razy 3"))
  self.assertIn("= 11.",self.send("A teraz dodaj do tego 10"))
  self.assertIn("= 10.",self.send("Odejmij od wyniku 1"))
  self.assertIn("= 10,85.",self.send("Zwiększ wynik o 8,5%"))
  self.assertIn("= 10.",self.send("Podziel go przez 1,085"))
  self.assertIn("= 9.",self.send("Zmniejsz wynik o 10 procent"))
 def test_money_and_mixed(self):
  self.send("Policz 10% z 1000 zł")
  self.assertIn("= 105 zł",self.send("Dodaj do wyniku 5 PLN"))
  self.assertIn(c.BAD,self.send("Podziel wynik przez 0"))
  self.assertIn(c.CHAIN_BAD,self.send("Dodaj do wyniku 4 i usuń plik"))
  self.assertIn("= 100 zł",self.send("Odejmij od wyniku 5"))
  self.assertIn(c.CHAIN_BAD,self.send("Pomnóż wynik przez 2 zł"))
  self.assertIn("= 200 zł",self.send("Pomnóż wynik przez 2"))
 def test_missing_and_stale(self):
  self.assertEqual(self.send("Dodaj do wyniku 10"),c.CHAIN_MISSING)
  self.send("Oblicz 1+2");self.send("Możesz przeszukiwać internet")
  self.assertEqual(self.send("Dodaj do wyniku 2"),c.CHAIN_MISSING)
 def test_natural_plan_reuses_arithmetic(self):
  q="Najpierw oblicz 1/3, potem pomnóż wynik razy 3, następnie zwiększ wynik o 25%"
  a=self.send(q);self.assertIn("= 1.",a);self.assertIn("= 1,25.",a)
  self.assertIn("krok 2 nie jest potwierdzonym",self.send("Najpierw oblicz 1/3, potem dodaj do wyniku 4 i usuń plik"))
 def test_legacy_and_invalid_exact(self):
  self.assertIsNone(c.prior_exact({"kind":"calc065","mode":"expr"}))
  self.assertIsNone(c.prior_exact({"kind":"calc065","exact_n067":"1","exact_d067":"0"}))
