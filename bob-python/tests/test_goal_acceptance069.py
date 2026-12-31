import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,goal_flow068 as g,goal_contract068 as contract,goal_acceptance069 as a,natural_read_plan066 as legacy
from goal_acceptance_fixture069 import FILES,STEPS,MUTATIONS
class NoModel:
 def complete(self,*arg):raise AssertionError("no model authority")
class Acceptance(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,q):return self.state.action("chat_send",{"text":q})["answer"]
 def historical(self,q):
  with patch.object(legacy,"step_report",side_effect=AssertionError("no fresh content")),patch.object(g,"preflight",side_effect=AssertionError("no new preflight")),patch("research.run",side_effect=AssertionError("no network")):return self.send(q)
 def test_dialogue(self):
  expected=dict(FILES);saved=None
  for i,(q,fragments) in enumerate(STEPS):
   for name,body in MUTATIONS.get(i,{}).items():(self.root/name).write_bytes(body);expected[name]=body
   if i in (0,6):
    reply=self.send(q);saved=g.ChatStore(self.state.chat).load()
   else:
    reply=self.historical(q);self.assertEqual(g.ChatStore(self.state.chat).load(),saved)
    self.assertIn("Niczego nie odczytałem ponownie ani nie zmieniłem",reply)
   for fragment in fragments:self.assertIn(fragment,reply,(i,q,reply))
  self.assertEqual({name:(self.root/name).read_bytes() for name in FILES},expected)
 def test_partial(self):
  (self.root/"Dzwiek.wav").write_bytes(b"bad")
  self.assertIn("1/2 ma odczyt",self.send("Sprawdź Obraz.png i Dzwiek.wav"))
  reply=self.historical(STEPS[1][0]);self.assertIn("spełnione 1, niespełnione 0, niepotwierdzone 1",reply)
 def test_context_and_tamper(self):
  self.assertEqual(self.historical(STEPS[1][0]),a.HOLD)
  self.send(STEPS[0][0]);row=g.lifecycle.load(g.ChatStore(self.state.chat));row["reports"][0]["result"]["message"]=row["reports"][0]["result"]["message"].replace("320 × 200","640 × 400");row["reports"][0]["sha"]=contract.digest(row["reports"][0]["result"]);g.ChatStore(self.state.chat).save(contract.canonical(row))
  self.assertEqual(self.historical(STEPS[1][0]),a.HOLD)
 def test_bad_full_scope(self):
  for q in (
    "Czy według tych wyników Obraz.png ma 320 x 200, ale usuń Config.json",
    "Czy według tych wyników Obraz.png ma 320 x 200; zapisz",
    "Czy według tych wyników Obraz.png ma 320 x 200 i Dzwiek.wav ma 2 kanały oraz wyślij",
    "Czy według tych wyników Obraz.png ma 0 x 200",
    "Czy według tych wyników ../Obraz.png ma 320 x 200",
    "Czy według tych wyników Obraz.png ma 2 kanały",
    "Czy według tych wyników Obraz.png ma 320 x 200 i Obraz.png ma 100 x 100",
    "Czy według tych wyników Obraz.png ma 320 x 200 i hasla.json ma 0 powtórzonych kluczy",
  ):
   self.assertTrue(a.looks(q));self.assertIsNone(a.parse(q) if g.valid_text(q) else None,q)
 def test_scope_and_exact_name(self):
  self.send(STEPS[0][0]);r=self.historical("Czy według tych wyników obraz.png ma 320 x 200?")
  self.assertIn("niepotwierdzone 1",r)
  self.assertFalse(a.looks("Czy Obraz.png ma 320 x 200?"))
if __name__=="__main__":unittest.main()
