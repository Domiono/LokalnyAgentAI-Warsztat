from pathlib import Path
import tempfile,unittest,json
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from portable_routine_fixture067 import *
import portable_routines067 as p,portable_lessons066 as helpers,project_routines065 as r
class PortableRoutines(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.base=Path(td.name)
  h=patch.object(Path,"home",return_value=self.base);h.start();self.addCleanup(h.stop)
  self.src=self.base/"source";self.src.mkdir();self.dst=self.base/"moved";self.dst.mkdir();seed(self.src);seed(self.dst,True)
  self.db=Memory(":memory:");self.addCleanup(self.db.db.close);self.s=State(Workspace(self.src),self.db,object())
  self.chat=lambda q:self.s.chat.send(q)["answer"]
 def save(self):
  self.assertIn("Zapisałem rutynę",self.chat(SAVE));self.assertIn("Zapisałem rutynę",self.chat(SECOND_SAVE))
 def move(self):
  data=(self.src/"BobRutyny.json").read_bytes();check_package(data);(self.dst/"BobRutyny.json").write_bytes(data)
  self.s=State(Workspace(self.dst),self.db,object());return data
 def test_cross_project_export_import_and_fresh_current_values(self):
  self.save();before=r.stored(self.s.chat)
  self.assertIn("Wyeksportowałem sprawdzone rutyny",self.chat(EXPORT))
  data=(self.src/"BobRutyny.json").read_bytes();self.assertNotIn(str(self.src).encode(),data)
  self.assertEqual(self.chat(EXPORT),helpers.EXISTS);self.assertEqual((self.src/"BobRutyny.json").read_bytes(),data)
  self.assertEqual(before,r.stored(self.s.chat));self.move();self.assertIn("projektu: 0",self.chat(LIST))
  self.assertIn("2 nowych, 0",self.chat(IMPORT));self.assertIn("0 nowych, 2",self.chat(IMPORT))
  a=self.chat(RUN);self.assertIn("Suma: 20",a);self.assertIn("JSON: 0.",a)
  self.assertEqual((self.dst/"Dane.csv").read_bytes(),CSV_CHANGED)
 def test_invalid_conflicting_partial_bundle_atomic(self):
  self.save();self.chat(EXPORT);good=self.move();path=self.dst/"BobRutyny.json";before=r.stored(self.s.chat)
  obj=json.loads(good);obj["routines"][1][1][0]="Usuń plik Config.json"
  for bad in (json.dumps(obj).encode(),b'{"format":"bad","routines":[]}',b'{"format":"bob-verified-routines-1","format":"bob-verified-routines-1","routines":[]}',b"x"*18000):
   path.write_bytes(bad);self.assertEqual(self.chat(IMPORT),p.BAD);self.assertEqual(r.stored(self.s.chat),before)
  path.write_bytes(good);(self.dst/"Dane.csv").write_bytes(b"X;Y\n5;7\n")
  self.assertEqual(self.chat(IMPORT),p.BAD);self.assertEqual(r.stored(self.s.chat),before)
  seed(self.dst,True);self.chat(SAVE.replace("Config.json","Other.json"));conflict=r.stored(self.s.chat)
  self.assertEqual(self.chat(IMPORT),p.BAD);self.assertEqual(r.stored(self.s.chat),conflict)
 def test_stale_source_pack_held_without_new_memory(self):
  self.save();self.chat(EXPORT);self.move();before=r.stored(self.s.chat);path=self.dst/"BobRutyny.json";original=p.import_data
  def changed(raw,project,data,w):
   value=original(raw,project,data,w);path.write_bytes(b"{}");return value
  with patch.object(p,"import_data",side_effect=changed):self.assertEqual(self.chat(IMPORT),helpers.STALE)
  self.assertEqual(r.stored(self.s.chat),before)
 def test_expected_hash_and_sensitive_package(self):
  self.save();self.chat("Zapisz rutyne Zla: Oblicz SHA256 pliku Dane.csv z "+"a"*64+"; Sprawdz duplikaty kluczy w pliku Config.json")
  self.assertEqual(self.chat(EXPORT),p.BAD);self.assertFalse((self.src/"BobRutyny.json").exists())
  self.assertEqual(self.chat(EXPORT.replace("BobRutyny.json","secret.json")),p.BAD)
