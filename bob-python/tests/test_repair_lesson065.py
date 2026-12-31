import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
from repair_lesson_fixture065 import *
import repair_lesson065 as lesson

class RepairLesson(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        home=patch.object(Path,"home",return_value=Path(td.name))
        home.start();self.addCleanup(home.stop)
        self.root=Path(td.name)
        self.file=self.root/"cost.py";self.file.write_bytes(OLD)
        self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
        self.w=Workspace(td.name);self.state=State(self.w,self.db,object())
        self.send=lambda message:self.state.chat.send(message)["answer"]

    def apply(self):
        self.state.action("apply",{"id":next(iter(self.w.pending))})

    def learn(self):
        self.assertIn("0/3",self.send(SAVE))
        self.assertIn("po zmianie 3/3",self.send(REPAIR))
        self.assertIn("Nie zastąpiłem",self.send(LEARN))
        self.apply()
        self.assertEqual(self.file.read_bytes(),FIXED)
        self.assertIn("ponownie zaliczyła 3/3",self.send(LEARN))

    def test_confirm_reuse_and_restart(self):
        self.learn()
        raw=lesson.stored(self.state.chat)
        # Only SHA-256 digests and case count may be persisted. A digest
        # can coincidentally contain substrings like "fee"; test structure
        # rather than treating random hexadecimal characters as source text.
        records=json.loads(raw)
        self.assertEqual(len(records),1)
        key,record=next(iter(records.items()))
        self.assertRegex(key,r"^[0-9a-f]{64}$")
        self.assertIsInstance(record,list);self.assertEqual(len(record),4)
        for digest in record[:3]:
            self.assertRegex(digest,r"^[0-9a-f]{64}$")
        self.assertEqual(record[3],3)
        self.assertNotIn("cost.py",raw)
        self.assertIn("już zapamiętana",self.send(LEARN))
        self.state=State(self.w,self.db,object())
        self.assertIn("Ponownie zaliczone próby: 3/3",self.send(CHECK))
        self.file.write_bytes(OLD)
        self.assertIn("Wróciła dokładnie",self.send(CHECK));self.assertFalse(self.w.pending)
        self.assertIn("Wróciła dokładnie",self.send(REPLAY))
        self.assertEqual(self.file.read_bytes(),OLD)
        self.apply();self.assertEqual(self.file.read_bytes(),FIXED)
        self.assertIn("Ponownie zaliczone próby: 3/3",self.send(CHECK))

    def test_requires_verified_approved_edit_and_exact_tests(self):
        self.send(SAVE);self.assertEqual(self.send(LEARN),lesson.BAD)
        self.file.write_bytes(FIXED);self.assertEqual(self.send(LEARN),lesson.BAD)
        self.file.write_bytes(OLD);self.send(REPAIR);self.apply()
        self.file.write_bytes(ALTERED);self.assertEqual(self.send(LEARN),lesson.BAD)
        self.assertEqual(lesson.stored(self.state.chat),"{}")

    def test_stale_source_tests_and_withdrawal(self):
        self.learn();self.file.write_bytes(ALTERED)
        self.assertEqual(self.send(REPLAY),lesson.STALE);self.assertFalse(self.w.pending)
        self.file.write_bytes(OLD);self.send(REPLAY)
        self.assertIn("Usunąłem",self.send(DROP))
        with self.assertRaisesRegex(ValueError,"Zmieniono testy"):
            self.apply()
        self.assertEqual(self.file.read_bytes(),OLD)

    def test_new_compatible_example_invalidates_snapshot(self):
        self.learn();self.file.write_bytes(OLD);self.send(REPLAY);self.send(CHANGE_TEST)
        with self.assertRaisesRegex(ValueError,"Zmieniono testy"):
            self.apply()
        self.assertEqual(self.file.read_bytes(),OLD)

    def test_project_boundary_and_corrupt_store(self):
        self.learn()
        other=self.root/"other";other.mkdir();(other/"cost.py").write_bytes(OLD)
        s=State(Workspace(other),self.db,object())
        self.assertEqual(s.chat.send(REPLAY)["answer"],lesson.MISSING)
        self.assertFalse(s.w.pending)
        self.db.db.execute("UPDATE chat_options SET value=? WHERE name=?",('{"bad":[1]}',lesson.KEY))
        self.assertEqual(self.send(DROP),lesson.BAD)
        self.assertEqual(lesson.stored(self.state.chat),'{"bad":[1]}')

    def test_neutral_route(self):
        for text in ("Czy potrafisz uczyć się?", "Nie "+LEARN, "Pokaż testy w cost.py"):
            self.assertIsNone(lesson.request(text))
        self.assertEqual(lesson.request("Odtwórz sprawdzoną naprawę wzoru w ../x.py"),("bad",None))
