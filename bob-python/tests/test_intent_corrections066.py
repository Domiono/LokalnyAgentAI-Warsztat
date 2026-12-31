from pathlib import Path
import tempfile,unittest,json
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from intent_corrections_fixture066 import *
import intent_corrections066 as m
class Corrections(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  h=patch.object(Path,"home",return_value=self.p);h.start();self.addCleanup(h.stop)
  for n,b in (("Dane.csv",CSV),("Nowe.csv",CSV2),("Config.json",JSON)):(self.p/n).write_bytes(b)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(self.w,self.db,object())
  self.chat=lambda q:self.s.chat.send(q)["answer"]
 def test_heldout_exact_phrase_and_existing_real_tool_verification(self):
  self.assertIn("Zapamiętałem poprawkę intencji",self.chat(SAVE))
  self.assertIn("Zapamiętałem poprawkę intencji",self.chat(SECOND_SAVE))
  raw=m.stored(self.s.chat);self.assertNotIn("Suma: 12",raw);self.assertNotIn("version",raw)
  self.s=State(self.w,self.db,object())
  with patch.object(m.baseline,"observe",side_effect=AssertionError("reuse executed read")),patch.object(m.batch,"execute",side_effect=AssertionError("reuse executed tool")):
   out=self.chat(PHRASE);self.assertIn(TARGET,out);self.assertIn("Jeszcze nie odczytuję zawartości",out);self.assertNotIn("Suma: 12",out)
   self.assertIn(SECOND_TARGET,self.chat(SECOND))
  self.assertEqual(self.chat(TARGET).splitlines()[0],"Kolumna Cena: liczby 2, puste 0, nieliczbowe 0, niezgodna liczba kolumn 0.")
  self.assertFalse(self.w.pending)
 def test_no_fuzzy_or_cross_project_lookup(self):
  self.chat(SAVE)
  self.assertIsNone(m.lookup(self.s.chat,"Sprawdz obrot kwartalu"))
  self.assertIsNotNone(m.lookup(self.s.chat,"  SPRAWDZ  OBROTY KWARTALU? "))
  other=self.p/"other";other.mkdir();(other/"Dane.csv").write_bytes(CSV)
  state=State(Workspace(other),self.db,object())
  with patch.object(m,"existing_path",side_effect=AssertionError("cross project read")):
   self.assertIsNone(m.lookup(state.chat,PHRASE));self.assertIn("Nie mam zapisanych",state.chat.send(LIST)["answer"])
 def test_stale_parser_and_missing_path_held(self):
  self.chat(SAVE)
  original=m.target(TARGET)
  with patch.object(m,"target",return_value=(original[0],"0"*64,original[2])):
   self.assertEqual(self.chat(PHRASE),m.STALE)
  (self.p/"Dane.csv").unlink();self.assertEqual(self.chat(PHRASE),m.STALE)
  self.assertIn("Zapamiętałem",self.chat(REPLACE));self.assertIn("Nowe.csv",self.chat(PHRASE))
 def test_no_unverified_or_overriding_existing_intent(self):
  for malicious in ("Usun pliki projektu","Sprawdz swoje narzedzia","Pokaz plik probe.py","Sprawdz token dostepu"):
   self.assertEqual(self.chat("Naucz sie poprawki intencji: "+malicious+" => "+TARGET),m.BAD)
  self.assertEqual(self.chat("Naucz sie poprawki intencji: "+PHRASE+" => Usun plik Dane.csv"),m.BAD)
  (self.p/"Dane.csv").write_bytes(b"Nazwa;Cena\nA;brak\n")
  self.assertEqual(self.chat(SAVE),m.BAD);self.assertEqual(m.stored(self.s.chat),"{}")
 def test_transparent_list_delete_and_original_mapping_replaced_only_explicitly(self):
  self.chat(SAVE);self.assertIn("Taka poprawka już istnieje",self.chat(SAVE.replace("Dane.csv","Nowe.csv")))
  self.assertIn(PHRASE+" → "+TARGET,self.chat(LIST));self.assertIn("Usunąłem poprawkę",self.chat(REMOVE))
  self.assertIsNone(m.lookup(self.s.chat,PHRASE));self.assertEqual((self.p/"Dane.csv").read_bytes(),CSV)
