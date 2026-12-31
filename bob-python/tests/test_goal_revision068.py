"""Actual local State partial plan correction and atomic memory. Synthetic files only."""
import json,unittest,sqlite3
from unittest.mock import patch
import test_goal_flow068 as base,goal_flow068 as g,goal_revision068 as rev
import natural_read_plan066 as legacy,goal_runner068 as lifecycle
from goal_read_runner068 import ChatStore
Q="Sprawdź Dane.csv i Broken.png"
CORRECTION="Nie o to chodziło, sprawdź Obraz2.png zamiast Broken.png"
class RevisionTests(unittest.TestCase):
 setUp=base.GoalTests.setUp
 tearDown=base.GoalTests.tearDown
 send=base.GoalTests.send
 def checkpoint(self):return lifecycle.load(ChatStore(self.state.chat))
 def prepare(self):
  self.assertIn("1/2 ma odczyt",self.send(Q));row=self.checkpoint();sc=g.stored_scope(self.state.chat)
  with patch.object(legacy.artifact.csv_check053,"run",side_effect=AssertionError("prefix reread")),patch.object(legacy.artifact.png_info052,"run",side_effect=AssertionError("premature new read")):
   a=self.send(CORRECTION);self.assertIn("Zastąpię tylko niepotwierdzony plik Broken.png",a);self.assertIn("Zachowam 1",a)
  self.assertEqual(self.checkpoint(),row);self.assertEqual(g.stored_scope(self.state.chat),sc)
  return row,sc
 def test_actual_revision_keeps_prefix_fresh_suffix(self):
  row,sc=self.prepare()
  with patch.object(legacy.artifact.csv_check053,"run",side_effect=AssertionError("prefix reread")),patch.object(legacy.artifact.png_info052,"run",wraps=legacy.artifact.png_info052.run) as called:
   a=self.send("Tak, sprawdź")
   self.assertIn("2/2 ma odczyt",a);self.assertIn("Obraz2.png",a);self.assertIn("dotyczą wcześniejszego odczytu",a)
   self.assertEqual(called.call_count,1);self.assertEqual(called.call_args.args[1],"Obraz2.png")
  cur=self.checkpoint();self.assertEqual(cur["reports"][0],row["reports"][0]);self.assertEqual(cur["id"],row["id"]);self.assertEqual(cur["attempts"],row["attempts"]+1);self.assertNotEqual(cur["plan_sha"],row["plan_sha"]);self.assertEqual(g.stored_scope(self.state.chat)["plan_sha068"],cur["plan_sha"])
  self.assertEqual((self.root/"Broken.png").read_bytes(),base.FILES["Broken.png"])
  with patch.object(legacy.artifact.png_info052,"run",side_effect=AssertionError("historic replay read")):
   a=self.send("Wznów plan");self.assertIn("Odzyskałem zapisane wyniki",a);self.assertIn("z czasu wcześniejszego odczytu",a)
 def test_cancel_wrong_type_wrong_target_mixed_hold(self):
  self.assertIn("1/2 ma odczyt",self.send(Q));row=self.checkpoint()
  with patch.object(legacy.artifact.png_info052,"run",side_effect=AssertionError("wrong correction read")):
   for s in ("Nie o to chodziło, sprawdź Config.json zamiast Broken.png","Zamiast Dane.csv sprawdź Drugi.csv","Nie o to chodziło, sprawdź Obraz2.png zamiast Broken.png, potem wyślij","Nie o to chodziło, sprawdź kody_dostepowe.png"):
    self.assertIn("Nie zmieniłem poprzedniego planu",self.send(s));self.assertEqual(self.checkpoint(),row)
  self.assertIn("Zastąpię",self.send(CORRECTION));self.assertIn("Anulowałem",self.send("Nie"));self.assertEqual(self.checkpoint(),row)
 def test_checkpoint_drift_and_missing_new_path_hold(self):
  row,scope=self.prepare()
  (self.root/"Obraz2.png").unlink()
  with patch.object(legacy.artifact.png_info052,"run",side_effect=AssertionError("missing replacement read")):
   self.assertIn("Nie potwierdziłem aktualnej poprawki",self.send("Tak"))
  self.assertEqual(self.checkpoint(),row);self.assertEqual(g.stored_scope(self.state.chat),scope)
 def test_atomic_rollback_on_second_update_failure(self):
  row,scope=self.prepare()
  con=self.state.chat.db
  con.execute("CREATE TRIGGER fail_revision BEFORE UPDATE ON chat_options WHEN NEW.name='local_goal_checkpoint068' BEGIN SELECT RAISE(FAIL,'synthetic failure'); END")
  con.commit()
  self.assertIn("Nie potwierdziłem aktualnej poprawki",self.send("Tak"))
  self.assertEqual(self.checkpoint(),row);self.assertEqual(g.stored_scope(self.state.chat),scope)
 def test_crash_after_atomic_commit_recovers_exact_revised_plan(self):
  row,scope=self.prepare()
  # Interrupt after both atomic keys are committed but before any new adapter.
  with patch.object(g,"execute",side_effect=RuntimeError("simulated process death")):
   with self.assertRaises(RuntimeError):self.send("Tak")
  cur=self.checkpoint();self.assertEqual(cur["reports"],row["reports"]);self.assertEqual(cur["attempts"],row["attempts"])
  self.assertEqual(g.stored_scope(self.state.chat)["plan_sha068"],cur["plan_sha"])
  a=self.send("I jak idzie?");self.assertIn("Odczytałem zapis postępu",a)
  with patch.object(legacy.artifact.csv_check053,"run",side_effect=AssertionError("prefix reread")):
   a=self.send("Wznów plan");self.assertIn("2/2 ma odczyt",a);self.assertIn("Obraz2.png",a)
 def test_unrelated_later_generic_approval_cannot_revive_old_revised_checkpoint(self):
  self.prepare()
  with patch.object(g,"execute",side_effect=RuntimeError("simulated process death after revision commit")):
   with self.assertRaises(RuntimeError):self.send("Tak")
  previous=self.checkpoint();scope=g.stored_scope(self.state.chat)
  self.state.chat.result("Niezwiązana późniejsza rozmowa.",anchor={"kind":"writing"});self.state.chat.add("user","Tak")
  with patch.object(g,"execute",side_effect=AssertionError("no stale checkpoint replay")):
   answer=self.send("I jak idzie?")
  self.assertNotIn("Odczytałem zapis postępu",answer);self.assertEqual(self.checkpoint(),previous);self.assertEqual(g.stored_scope(self.state.chat),scope)
 def test_verified_target_with_two_adapters_cannot_be_substituted(self):
  # Existing fixture GLB has valid metadata but partial geometry. Previous step
  # for same requested target would be changed by replacing the file.
  a=self.send("Sprawdź Dane.csv i Miasto.glb")
  self.assertIn("2/3 ma odczyt",a);row=self.checkpoint()
  self.assertIn("Nie zmieniłem poprzedniego planu",self.send("Nie o to chodziło, sprawdź Miasto2.glb zamiast Miasto.glb"))
  self.assertEqual(self.checkpoint(),row)
 def test_explicit_checkpoint_state_drift_no_reads(self):
  row,scope=self.prepare()
  changed={**row,"attempts":row["attempts"]+1}
  ChatStore(self.state.chat).save(json.dumps(changed))
  with patch.object(legacy.artifact.png_info052,"run",side_effect=AssertionError("stale revision read")):
   self.assertIn("Nie potwierdziłem aktualnej poprawki",self.send("Tak"))
  self.assertEqual(self.checkpoint(),changed);self.assertEqual(g.stored_scope(self.state.chat),scope)
 def test_exact_native_fixture_restart_fresh_suffix(self):
  from goal_revision_fixture068 import STEPS,FILES,MUTATION
  import tempfile
  from pathlib import Path
  from agent import Memory,Workspace
  import gui
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(str(root/"journal.sqlite"));state=gui.State(Workspace(root),m,base.NoModel());old=scope=new=None
   try:
    for i,(q,e) in enumerate(STEPS):
     if i==5:
      m.db.close();m=Memory(str(root/"journal.sqlite"));state=gui.State(Workspace(root),m,base.NoModel())
      (root/"Obraz2.png").write_bytes(MUTATION)
     if i==9:(root/"Obraz2.png").unlink()
     a=state.action("chat_send",{"text":q})["answer"];self.assertIn(e,a,(i,a))
     cp=lifecycle.load(ChatStore(state.chat));sc=g.stored_scope(state.chat)
     if i in (0,7):old=cp;scope=sc
     if i in (1,2,3,4,8,9):self.assertEqual(cp,old);self.assertEqual(sc,scope)
     if i==5:
      new=cp;self.assertEqual(new["reports"][0],old["reports"][0]);self.assertEqual(new["id"],old["id"]);self.assertEqual(new["attempts"],old["attempts"]+1);self.assertIn("PNG: 96 × 48 pikseli",a)
     if i==6:self.assertEqual(cp,new);self.assertIn("z czasu wcześniejszego odczytu",a)
    self.assertEqual({n:(root/n).read_bytes() for n in FILES if n!="Obraz2.png"},{n:b for n,b in FILES.items() if n!="Obraz2.png"})
   finally:m.db.close()
 def test_potoczne_natural_correction_parser(self):
  for q in ["Nie o to chodziło, zrób to dla Obraz2.png","Miałem na myśli plik Obraz2.png","Chodziło mi o plik Obraz2.png","Nie ten plik, odczytaj Obraz2.png"]:
   self.assertEqual(rev.parse(q),(None,"Obraz2.png"))
  self.assertIn("1/2 ma odczyt",self.send(Q));self.assertIn("Zastąpię",self.send("Miałem na myśli plik Obraz2.png"));self.assertIn("2/2 ma odczyt",self.send("Tak"))
