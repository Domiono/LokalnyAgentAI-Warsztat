import tempfile,unittest
from agent import Workspace,Memory
import gui,chat_calculator065 as c
class NoModel:
 def complete(self,*arg):raise AssertionError
class CalcChat(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.m=Memory(":memory:");self.state=gui.State(Workspace(self.t.name),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_calc_exact_and_precedence(self):
  for q,expected in [("Ile to 0,1+0,2?","= 0,3"),("Oblicz 10+2*3","= 16"),("Policz (10+2)*3","= 36"),("Oblicz -2*(3+4)","= -14"),("Ile wynosi 1/3?","dokładnie 1/3")]:
   self.assertIn(expected,self.send(q))
 def test_percent_context(self):
  self.assertIn("8,5% z 4000 zł = 340 zł",self.send("Ile wynosi 8,5% z 4000 zł?"))
  self.assertIn("8,5% z 5800 zł = 493 zł",self.send("A przy 5800 zł?"))
  self.assertIn("10% z 5800 zł = 580 zł",self.send("A gdy 10%?"))
 def test_reject_unsafe_and_malformed(self):
  for q in ["Oblicz 1/0","Oblicz (1+2","Oblicz 1 2+3","Oblicz 999999999999*999999999999"]:
   self.assertEqual(self.send(q),c.BAD)
  self.assertIsNone(c.request("Oblicz 1+2 i zapisz wynik w pliku",{}))
  self.assertIsNone(c.request("A przy 5800 zł",{}))
  self.assertIsNone(c.request("Oblicz __import__('os')",{}))
