from pathlib import Path
import tempfile,unittest,hashlib
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from intent_corrections_fixture066 import *
import intent_corrections066 as m
class VerifiedTransfer(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  h=patch.object(Path,"home",return_value=self.p);h.start();self.addCleanup(h.stop)
  for n,b in (("Dane.csv",CSV),("Nowe.csv",CSV2),("Config.json",JSON),("Inne.json",b'{"ready":true}'),("A.txt",b'a'),("B.txt",b'b')):(self.p/n).write_bytes(b)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(self.w,self.db,object())
  self.chat=lambda q:self.s.chat.send(q)["answer"]
 def ask(self,phrase,path):return self.chat("Zaproponuj odczyt "+phrase+" dla pliku "+path)
 def test_transfer_csv_exact_new_path_same_column_no_memory_or_values(self):
  self.assertIn("Zapamiętałem",self.chat(SAVE))
  before=m.stored(self.s.chat)
  self.s=State(self.w,self.db,object()) # cross-session
  with patch.object(m.baseline,"observe",wraps=m.baseline.observe) as observe:
   answer=self.ask(PHRASE,"Nowe.csv")
   self.assertEqual(observe.call_count,2)
  command="Podsumuj kolumnę Cena w pliku Nowe.csv"
  self.assertIn(command,answer);self.assertNotIn("Suma:",answer)
  self.assertEqual(m.stored(self.s.chat),before);self.assertFalse(self.w.pending)
  self.assertIn("Suma: 20",self.chat(command))
  self.assertEqual((self.p/"Nowe.csv").read_bytes(),CSV2)
 def test_transfer_json_hash_and_no_digest_portability(self):
  self.chat(SECOND_SAVE)
  out=self.ask(SECOND,"Inne.json")
  self.assertIn("Sprawdź duplikaty kluczy w pliku Inne.json",out);self.assertNotIn("Powtórzone klucze",out)
  phrase="Sprawdz odcisk raportu"
  self.assertIn("Zapamiętałem",self.chat("Naucz sie poprawki intencji: "+phrase+" => Oblicz SHA-256 pliku A.txt"))
  self.assertIn("Oblicz SHA-256 pliku B.txt",self.ask(phrase,"B.txt"))
  cannot="Sprawdz zgodnosc raportu"
  self.assertIn("Zapamiętałem",self.chat("Naucz sie poprawki intencji: "+cannot+" => Oblicz SHA-256 pliku A.txt z "+hashlib.sha256(b'a').hexdigest()))
  self.assertEqual(self.ask(cannot,"B.txt"),m.TRANSFER_BAD)
 def test_transfer_complete_glb_measurement(self):
  from glb_scene_fixture060 import fixture
  (self.p/"Model.glb").write_bytes(fixture());(self.p/"Drugi.glb").write_bytes(fixture())
  phrase="Sprawdz domek siatka"
  self.assertIn("Zapamiętałem",self.chat("Naucz sie poprawki intencji: "+phrase+" => Sprawdz wymiary siatek GLB w pliku Model.glb"))
  answer=self.ask(phrase,"Drugi.glb")
  self.assertIn("Sprawdź wymiary siatek GLB w pliku Drugi.glb",answer)
  self.assertNotIn("potwierdzone wymiary prymitywów",answer)
  (self.p/"Drugi.glb").write_bytes(b"bad")
  self.assertEqual(self.ask(phrase,"Drugi.glb"),m.TRANSFER_BAD)
 def test_conflicting_definition_and_parser_fingerprint_hold(self):
  self.chat(SAVE)
  original=m.target(TARGET)
  with patch.object(m,"target",return_value=(original[0],"0"*64,original[2])):
   self.assertEqual(self.ask(PHRASE,"Nowe.csv"),m.TRANSFER_BAD)
  original_observe=m.baseline.observe
  def changed(w,plan):
   value=original_observe(w,plan)
   self.s.chat.db.execute("UPDATE chat_options SET value=? WHERE name=?",("{}",m.KEY))
   self.s.chat.db.commit()
   return value
  with patch.object(m.baseline,"observe",side_effect=changed):
   self.assertEqual(self.ask(PHRASE,"Nowe.csv"),m.STALE)
  self.assertEqual(m.stored(self.s.chat),"{}")
 def test_bounds_and_stale_sources_and_schema_and_cross_project(self):
  self.chat(SAVE)
  for path in ("Dane.csv","../Nowe.csv","secret.csv","Config.json","missing.csv","Nowe.csv; wyslij"):
   self.assertEqual(self.ask(PHRASE,path),m.TRANSFER_BAD)
  self.assertEqual(self.ask("Sprawdz obrot kwartalu","Nowe.csv"),m.MISSING)
  (self.p/"Nowe.csv").write_bytes(b"Nazwa;Inna\nA;8\n")
  self.assertEqual(self.ask(PHRASE,"Nowe.csv"),m.TRANSFER_BAD)
  (self.p/"Nowe.csv").write_bytes(CSV2);(self.p/"Dane.csv").unlink()
  self.assertEqual(self.ask(PHRASE,"Nowe.csv"),m.TRANSFER_BAD)
  other=self.p/"other";other.mkdir()
  self.s=State(Workspace(other),self.db,object())
  self.assertEqual(self.ask(PHRASE,"Nowe.csv"),m.MISSING)
