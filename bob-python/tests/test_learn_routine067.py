from pathlib import Path
import tempfile,unittest
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from learn_routine_fixture067 import *
import learn_routine067 as learn,project_routines065 as routines
class LearnPlan(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  h=patch.object(Path,"home",return_value=self.p);h.start();self.addCleanup(h.stop)
  (self.p/"Dane.csv").write_bytes(CSV);(self.p/"Config.json").write_bytes(JSON)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(self.w,self.db,object())
  self.chat=lambda q:self.s.chat.send(q)["answer"]
 def test_actual_success_reuse_after_restart_and_changed_data(self):
  self.assertIn("Suma: 12",self.chat(PLAN));self.assertIn("learn_routine067",self.s.chat.last_anchor())
  self.assertIn("Zapamiętałem sprawdzony plan jako rutynę Kontrola",self.chat(LEARN_PLAN))
  raw=routines.stored(self.s.chat)
  self.assertIn("Dane.csv",raw);self.assertNotIn("Suma:",raw)
  (self.p/"Dane.csv").write_bytes(CSV_CHANGED);(self.p/"Config.json").write_bytes(JSON_CHANGED)
  self.s=State(self.w,self.db,object());out=self.chat(RUN_PLAN)
  self.assertIn("Suma: 20",out);self.assertIn("JSON: 0.",out)
  self.assertEqual((self.p/"Dane.csv").read_bytes(),CSV_CHANGED)
 def test_stale_bad_and_intervening(self):
  self.chat(PLAN);(self.p/"Dane.csv").write_bytes(CSV_CHANGED)
  self.assertEqual(self.chat(LEARN_PLAN),learn.BAD)
  self.chat(PLAN);self.chat(LIST);self.assertEqual(self.chat(LEARN_PLAN),learn.BAD)
  (self.p/"Dane.csv").write_bytes(b"X;Y\n5;7\n")
  self.chat(PLAN);self.assertNotIn("learn_routine067",self.s.chat.last_anchor());self.assertEqual(self.chat(LEARN_PLAN),learn.BAD)
  self.assertEqual(routines.stored(self.s.chat),"{}")
 def test_collision_and_scope(self):
  self.chat(PLAN);self.chat(LEARN_PLAN);before=routines.stored(self.s.chat)
  self.chat(PLAN);self.assertIn("Taka rutyna już istnieje",self.chat(LEARN_PLAN));self.assertEqual(routines.stored(self.s.chat),before)
  self.chat(PLAN)
  other=self.p/"other";other.mkdir();(other/"Dane.csv").write_bytes(CSV);(other/"Config.json").write_bytes(JSON)
  self.s=State(Workspace(other),self.db,object());self.assertEqual(self.chat(LEARN_PLAN),learn.BAD)
 def test_mixed_write_block(self):
  answer=self.chat(PLAN.replace("Sprawdz duplikaty kluczy w pliku Config.json","Skasuj plik Config.json"))
  self.assertIn("Plan nie został uruchomiony",answer);self.assertEqual(self.chat(LEARN_PLAN),learn.BAD)
  self.assertEqual((self.p/"Config.json").read_bytes(),JSON)
