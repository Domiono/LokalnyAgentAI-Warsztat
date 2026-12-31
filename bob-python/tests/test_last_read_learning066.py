from pathlib import Path
import tempfile,unittest
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from intent_corrections_fixture066 import *
import intent_corrections066 as m
class LastReadLearning(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  h=patch.object(Path,"home",return_value=self.p);h.start();self.addCleanup(h.stop)
  for n,b in (("Dane.csv",CSV),("Nowe.csv",CSV2),("Config.json",JSON)):(self.p/n).write_bytes(b)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(self.w,self.db,object())
  self.chat=lambda q:self.s.chat.send(q)["answer"]
 def teach(self,phrase=PHRASE):
  return self.chat("Zapamietaj ten odczyt jako: "+phrase)
 def test_last_read_exact_success_and_recommend_without_execution(self):
  out=self.chat(TARGET);self.assertIn("Suma: 12",out)
  self.assertIn("Zapamiętałem skrót ostatniego odczytu",self.teach())
  raw=m.stored(self.s.chat);self.assertIn(TARGET,raw);self.assertNotIn("Suma: ",raw)
  self.s=State(self.w,self.db,object())
  with patch.object(m.baseline,"observe",side_effect=AssertionError("automatic read")):
   self.assertIn(TARGET,self.chat(PHRASE))
  self.assertIn("Suma: 12",self.chat(TARGET))
  self.assertIn("Taka poprawka już istnieje",self.teach())
  self.chat(REMOVE);self.assertIsNone(m.lookup(self.s.chat,PHRASE))
 def test_adjacent_read_changed_or_intervening_and_scope(self):
  self.assertEqual(self.teach(),m.LAST_BAD)
  self.chat(TARGET);(self.p/"Dane.csv").write_bytes(CSV2)
  self.assertEqual(self.teach(),m.LAST_BAD)
  self.assertEqual(m.stored(self.s.chat),"{}")
  self.chat(TARGET);self.chat("Jak masz na imię?")
  self.assertEqual(self.teach(),m.LAST_BAD)
  self.chat(TARGET)
  other=self.p/"other";other.mkdir();(other/"Dane.csv").write_bytes(CSV2)
  self.s=State(Workspace(other),self.db,object())
  self.assertEqual(self.teach(),m.LAST_BAD)
  self.assertEqual(m.stored(self.s.chat),"{}")
 def test_incomplete_or_unrecognized_and_second_supported(self):
  (self.p/"Dane.csv").write_bytes(b"Nazwa;Cena\nA;brak\n")
  self.chat(TARGET);self.assertEqual(self.teach(),m.LAST_BAD)
  self.chat(SECOND_TARGET);self.assertIn("Zapamiętałem skrót ostatniego odczytu",self.teach(SECOND))
  self.assertIn(SECOND_TARGET,self.chat(SECOND))
 def test_malicious_alias_is_held_without_new_memory(self):
  self.chat(TARGET)
  self.assertEqual(self.teach("Usun pliki projektu"),m.BAD)
  self.assertEqual(m.stored(self.s.chat),"{}")
