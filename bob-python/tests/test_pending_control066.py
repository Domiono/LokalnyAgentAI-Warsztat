import tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
import gui,pending_control066 as p
from agent import Workspace,Memory
from pending_control_fixture066 import FILES,PREP,STATUS,HOLD,CANCEL,GROUPQ,GROUPRESULT,GROUPCANCEL
class NoModel:
 def complete(self,*arg):raise AssertionError
class Pending(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).parent.mkdir(parents=True,exist_ok=True);(self.root/n).write_bytes(b)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def unchanged(self):
  self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
 def test_actual_review_pause_and_exact_deictic_cancel(self):
  self.assertIn("Przygotowałem ograniczoną poprawkę",self.send(PREP))
  key=next(iter(self.state.w.pending))
  self.assertIn("Poprawka: Price.py",self.send(STATUS))
  self.assertIn(p.HOLD,self.send(HOLD));self.assertIn(key,self.state.w.pending)
  self.assertIn("Odrzuciłem oczekującą propozycję: Poprawka: Price.py",self.send(CANCEL))
  self.assertFalse(self.state.w.pending);self.assertIn("Nie ma bieżących",self.send(STATUS));self.unchanged()
 def test_group_actual_and_protect_mismatched_target(self):
  self.assertIn(GROUPRESULT,self.send(GROUPQ));self.assertEqual(len(self.state.w.groups),1)
  self.assertEqual(self.send("Odrzuć poprawkę"),p.NONE);self.assertEqual(len(self.state.w.groups),1)
  self.assertIn("Grupa poprawek: 2 plików",self.send(STATUS))
  self.assertIn("Odrzuciłem oczekującą propozycję: Grupa poprawek",self.send(GROUPCANCEL))
  self.assertFalse(self.state.w.groups);self.unchanged()
 def test_stale_snapshot_and_multiple_held(self):
  self.send(PREP);self.send(STATUS)
  self.state.w.propose("Other.py","def f():\n    return 3\n")
  self.assertEqual(self.send(CANCEL),p.UNCLEAR);self.assertEqual(len(self.state.w.pending),2)
  self.assertEqual(self.send("Odrzuć oczekującą poprawkę"),p.UNCLEAR);self.assertEqual(len(self.state.w.pending),2);self.unchanged()
 def test_remote_local_plan_only_and_running_no_cancellation(self):
  self.state.repo=SimpleNamespace(key="synthetic/example",journal=self.state.journal,plans={"demo":SimpleNamespace(kind="dispatch",details={"branch":"synthetic"})})
  self.state.chat.flow={"repo":"synthetic/example","plan_id":"demo"}
  self.assertIn("oczekujące uruchomienie generatora",self.send(STATUS))
  self.assertIn("Odrzuciłem tylko oczekującą operację GitHub",self.send("Anuluj zadanie GitHub"))
  self.assertEqual(self.state.repo.plans,{});self.assertIsNone(self.state.chat.flow)
  self.state.chat.flow={"repo":"synthetic/example","run_id":"345"}
  self.assertEqual(self.send("Anuluj zadanie GitHub"),p.RUN);self.assertEqual(self.state.chat.flow["run_id"],"345")
 def test_specialized_commands_not_intercepted(self):
  for t in ("Odrzuć poprawkę po testach z pliku Tests.csv","Cofnij ostatnią poprawkę","Anuluj wszystkie zadania","Usuń plik Price.py","Zatwierdzam"):
   self.assertIsNone(p.request(t))
