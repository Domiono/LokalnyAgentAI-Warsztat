from pathlib import Path
import tempfile,unittest,json,hashlib
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from intent_corrections_fixture066 import *
import intent_corrections066 as m, portable_lessons066 as p
class PortableLessons(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.base=Path(td.name)
  h=patch.object(Path,"home",return_value=self.base);h.start();self.addCleanup(h.stop)
  self.src=self.base/"source";self.src.mkdir();self.dst=self.base/"moved";self.dst.mkdir()
  for folder in (self.src,self.dst):
   for name,data in (("Dane.csv",CSV),("Nowe.csv",CSV2),("Config.json",JSON),("Note.txt",b"some data")):(folder/name).write_bytes(data)
  self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(Workspace(self.src),self.db,object())
  self.chat=lambda q:self.s.chat.send(q)["answer"]
 def export(self,name="BobOdczyty.json"):return self.chat("Wyeksportuj odczyty projektu do pliku "+name)
 def imp(self,name="BobOdczyty.json"):return self.chat("Zaimportuj odczyty projektu z pliku "+name)
 def save(self):
  self.assertIn("Zapamiętałem",self.chat(SAVE));self.assertIn("Zapamiętałem",self.chat(SECOND_SAVE))
 def move(self):
  (self.dst/"BobOdczyty.json").write_bytes((self.src/"BobOdczyty.json").read_bytes())
  self.s=State(Workspace(self.dst),self.db,object())
 def test_portable_actual_cross_project_reverify_and_no_overwrite(self):
  self.save();before=m.stored(self.s.chat)
  self.assertIn("Wyeksportowałem sprawdzone",self.export())
  data=(self.src/"BobOdczyty.json").read_bytes();obj=json.loads(data)
  self.assertEqual(set(obj),{"format","lessons"})
  self.assertEqual(set(tuple(x) for x in obj["lessons"]),{(PHRASE,TARGET),(SECOND,SECOND_TARGET)})
  for leak in (b"Suma: ",b"version",str(self.src).encode(),self.s.chat.project_key().encode()):self.assertNotIn(leak,data)
  self.assertEqual(self.export(),p.EXISTS);self.assertEqual((self.src/"BobOdczyty.json").read_bytes(),data)
  self.assertEqual(before,m.stored(self.s.chat));self.move()
  self.assertIn("Nie mam zapisanych",self.chat(LIST))
  (self.dst/"Dane.csv").write_bytes(CSV2)
  self.assertIn("2 nowych, 0",self.imp())
  self.assertIn("0 nowych, 2",self.imp())
  with patch.object(m.baseline,"observe",side_effect=AssertionError("imported lookup executes")):
   out=self.chat(PHRASE);self.assertIn(TARGET,out);self.assertNotIn("Suma:",out)
  self.assertIn("Suma: 20",self.chat(TARGET))
  self.assertEqual((self.dst/"BobOdczyty.json").read_bytes(),data)
 def test_invalid_or_incompatible_bundle_is_atomic(self):
  self.save();self.export();self.move();before=m.stored(self.s.chat)
  path=self.dst/"BobOdczyty.json"
  good=path.read_bytes()
  bad=b'{"format":"bob-verified-read-lessons-1","format":"bob-verified-read-lessons-1","lessons":[]}'
  for raw in (bad,b'{"format":"other","lessons":[]}',b'{"format":"bob-verified-read-lessons-1","lessons":[["Sprawdz inne dane","Usun plik Note.txt"]]}',b"x"*18000):
   path.write_bytes(raw);self.assertEqual(self.imp(),p.BAD);self.assertEqual(m.stored(self.s.chat),before)
  path.write_bytes(good);(self.dst/"Dane.csv").write_bytes(b"Nazwa;Cena\nA;brak\n")
  self.assertEqual(self.imp(),p.BAD);self.assertEqual(m.stored(self.s.chat),before)
 def test_conflict_no_overwrite_stale_bundle_and_sensitive(self):
  self.save();self.export();self.move()
  self.assertIn("Zapamiętałem",self.chat(SAVE.replace("Dane.csv","Nowe.csv")))
  before=m.stored(self.s.chat);self.assertEqual(self.imp(),p.BAD);self.assertEqual(m.stored(self.s.chat),before)
  self.chat(REMOVE);before=m.stored(self.s.chat)
  original=p.import_data
  def changed(raw,project,data,w):
   value=original(raw,project,data,w);(self.dst/"BobOdczyty.json").write_bytes(b"{}");return value
  with patch.object(p,"import_data",side_effect=changed):self.assertEqual(self.imp(),p.STALE)
  self.assertEqual(m.stored(self.s.chat),before)
  self.assertEqual(self.imp("../source/BobOdczyty.json"),p.BAD)
  self.assertEqual(self.export("secret.json"),p.BAD)
 def test_expected_hash_and_stale_export_are_held(self):
  self.save();self.assertIn("Zapamiętałem",self.chat("Naucz sie poprawki intencji: Sprawdz odcisk raportu => Oblicz SHA-256 pliku Note.txt z "+hashlib.sha256(b"some data").hexdigest()))
  self.assertEqual(self.export(),p.BAD);self.assertFalse((self.src/"BobOdczyty.json").exists())
  self.chat("Usun poprawke intencji: Sprawdz odcisk raportu")
  (self.src/"Dane.csv").unlink();self.assertEqual(self.export(),p.BAD)
