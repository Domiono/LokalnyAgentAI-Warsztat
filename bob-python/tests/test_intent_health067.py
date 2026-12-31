from pathlib import Path
import tempfile,unittest
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from intent_corrections_fixture066 import *
import intent_health067 as h,intent_corrections066 as m,intent_retrieve066 as r
AUDIT="Sprawdz wszystkie zapamietane odczyty projektu"
LIST_HEALTH="Pokaz wyniki audytu odczytow projektu"
CLEAR="Usun wyniki audytu odczytow projektu"
class IntentHealth(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  patcher=patch.object(Path,"home",return_value=self.p);patcher.start();self.addCleanup(patcher.stop)
  for n,b in (("Dane.csv",CSV),("Nowe.csv",CSV2),("Config.json",JSON)):(self.p/n).write_bytes(b)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(self.w,self.db,object())
  self.chat=lambda q:self.s.chat.send(q)["answer"]
  self.chat(SAVE);self.chat(SECOND_SAVE)
 def test_actual_schema_change_holds_exact_and_contextual_until_explicit_reaudit(self):
  self.assertIn("Potwierdzone 2/2; wstrzymane 0",self.chat(AUDIT))
  self.assertNotIn("Suma:",h.stored(self.s.chat))
  (self.p/"Dane.csv").write_bytes(b"Nazwa;Inna\nA;5\n")
  self.assertIn(TARGET,self.chat(PHRASE)) # do not silently read or claim health until explicit audit
  result=self.chat(AUDIT);self.assertIn("Potwierdzone 1/2; wstrzymane 1",result);self.assertIn(PHRASE+": odczyt niepełny",result)
  self.s=State(self.w,self.db,object())
  with patch.object(m.baseline,"observe",side_effect=AssertionError("automatic file read")):
   self.assertEqual(self.chat(PHRASE),h.HELD)
   self.assertEqual(self.chat("Znajdz podobny odczyt: Ile obrotow w kwartale?"),h.HELD)
   self.assertIn(SECOND_TARGET,self.chat(SECOND))
  (self.p/"Dane.csv").write_bytes(CSV2);self.assertEqual(self.chat(PHRASE),h.HELD)
  self.assertIn("Potwierdzone 2/2; wstrzymane 0",self.chat(AUDIT))
  self.assertIn(TARGET,self.chat(PHRASE));self.assertIn("Podobne zapamiętane odczyty",self.chat("Znajdz podobny odczyt: Ile obrotow w kwartale?"))
 def test_invalid_definition_scope_and_replacement_clear(self):
  (self.p/"Dane.csv").unlink();self.assertIn("brak dostępnego pliku; propozycja wstrzymana",self.chat(AUDIT))
  self.assertEqual(self.chat(PHRASE),h.HELD)
  self.assertIn("Zapamiętałem",self.chat(REPLACE));self.assertIn("Nowe.csv",self.chat(PHRASE))
  self.assertIn("bez audytu 1",self.chat(LIST_HEALTH))
  (self.p/"Nowe.csv").write_bytes(b"Nazwa;Cena\nA;?\n");self.chat(AUDIT);self.assertEqual(self.chat(PHRASE),h.HELD)
  self.assertIn("Usunąłem wyniki audytu",self.chat(CLEAR))
  self.assertIn("Nowe.csv",self.chat(PHRASE))
  self.assertIn("bez audytu 2",self.chat(LIST_HEALTH))
 def test_old_candidate_selection_cannot_bypass_quarantine(self):
  raw=m.stored(self.s.chat);project=self.s.chat.project_key()
  _,anchor=r.search(raw,project,"Ile obrotow w kwartale?",lambda p:m.existing_path(self.w,p))
  (self.p/"Dane.csv").write_bytes(b"Nazwa;Inna\nA;5\n");self.chat(AUDIT)
  self.assertEqual(r.select(raw,project,1,anchor,lambda p:m.existing_path(self.w,p),h.stored(self.s.chat)),h.HELD)
 def test_changed_memory_snapshot_and_project_boundary(self):
  before=h.stored(self.s.chat)
  real=h.observed
  def changed(w,row):
   value=real(w,row)
   self.db.db.execute("UPDATE chat_options SET value=? WHERE name=?",("{}",m.KEY));self.db.db.commit()
   return value
  with patch.object(h,"observed",side_effect=changed):
   self.assertEqual(self.chat(AUDIT),h.STALE)
  self.assertEqual(h.stored(self.s.chat),before)
  self.chat(SAVE);(self.p/"Dane.csv").write_bytes(b"Nazwa;Inna\nA;5\n");self.chat(AUDIT)
  other=self.p/"other";other.mkdir();(other/"Dane.csv").write_bytes(CSV);self.s=State(Workspace(other),self.db,object())
  self.chat(SAVE);self.assertIn(TARGET,self.chat(PHRASE));self.assertIn("bez audytu 1",self.chat(LIST_HEALTH))
