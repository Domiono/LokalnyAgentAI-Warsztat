import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui,plan_step067 as n,natural_read_plan066 as plan
from agent import Workspace,Memory
from plan_step_fixture067 import FILES,PLAN,NEW,CASES
class NoModel:
 def complete(self,*arg):raise AssertionError("model not authorized")
class Step(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_selected_step_only_and_changed_report(self):
  a=self.send(PLAN);self.assertIn("Suma: 25",a)
  for i,(q,*expected) in enumerate(CASES):
   if i==2:(self.root/"Second.csv").write_bytes(NEW)
   with patch.object(plan.old.csv_stats054,'run',wraps=plan.old.csv_stats054.run) as called:
    ans=self.send(q)
    for x in expected:self.assertIn(x,ans)
    self.assertEqual(called.call_count,1 if i<3 else 0)
    if i<3:self.assertEqual(called.call_args.args[1],"First.csv" if i==1 else "Second.csv")
  self.assertEqual((self.root/"First.csv").read_bytes(),FILES["First.csv"])
  self.assertEqual((self.root/"Second.csv").read_bytes(),NEW)
  self.assertFalse(self.state.w.pending)
 def test_no_context(self):
  self.assertIn(n.MISSING,self.send("Powtórz krok 2"))
  self.send(PLAN);self.send("Możesz przeszukiwać internet")
  self.assertIn(n.MISSING,self.send("Powtórz krok 2"))
 def test_source_and_reset_and_missing_file(self):
  self.send(PLAN);(self.root/"Second.csv").unlink();self.assertIn("Nie potwierdziłem odczytu",self.send("Powtórz krok 2"))
  self.state.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE role='user'");self.assertIn(n.MISSING,self.send("Powtórz krok 1"))
 def test_calculations_follow_same_scope(self):
  self.send("Najpierw przelicz 180 l/h na l/min, potem dla 300")
  self.assertIn("300 l/h = 5 l/min.",self.send("Przelicz ponownie punkt 2"))
 def test_bounded_request(self):
  for q in ["Powtórz drugi krok","powtorz drugi krok","Teraz sprawdź ponownie punkt 2","porównaj z poprzednim wynikiem drugi krok"]:
   self.assertEqual(n.request(q),2,q)
  for q in ["Powtórz krok 2 i wyślij","Powtórz krok 7","Powtórz krok 2 i 3"]:self.assertEqual(n.request(q),0,q)
  for q in ["napisz drugi krok","czy można powtórzyć krok 2"]:self.assertIsNone(n.request(q),q)
