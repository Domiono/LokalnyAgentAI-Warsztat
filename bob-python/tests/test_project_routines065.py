import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from agent import Memory,Workspace
from gui import State
from project_routines_fixture065 import *
import project_routines065 as r

class Routines(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup)
        home=patch.object(Path,"home",return_value=Path(td.name));home.start();self.addCleanup(home.stop)
        self.root=Path(td.name);self.csv=self.root/"Dane.csv";self.csv.write_bytes(CSV)
        self.conf=self.root/"Config.json";self.conf.write_bytes(JSON)
        self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
        self.state=State(self.w,self.db,object())
        self.send=lambda message:self.state.chat.send(message)["answer"]
    def test_learn_and_replay_readonly_fresh_data_restart(self):
        with patch.object(self.w,"path",side_effect=AssertionError("premature file read")):
            self.assertIn("Zapisałem rutynę",self.send(SAVE))
        self.assertIn("Przeglad — 2 kroków",self.send(LIST))
        self.assertIn("Dane.csv",self.send(SHOW))
        first=self.send(RUN)
        self.assertIn("Suma: 12",first);self.assertIn("JSON: 1.",first)
        self.assertFalse(self.w.pending);self.assertFalse(self.w.groups)
        self.csv.write_bytes(CSV_CHANGED);self.conf.write_bytes(JSON_CHANGED)
        self.state=State(self.w,self.db,object())
        after=self.send(RUN);self.assertIn("Suma: 20",after);self.assertIn("JSON: 0.",after)
        self.assertEqual(self.csv.read_bytes(),CSV_CHANGED);self.assertEqual(self.conf.read_bytes(),JSON_CHANGED)
    def test_invalid_entire_plan_never_reads_or_stores(self):
        with patch.object(self.w,"path",side_effect=AssertionError("file read")):
            for cmd in (INVALID,SAVE.replace("Dane.csv","../Dane.csv"),SAVE.replace("Config.json","secret.json"),
                        "Zapisz rutyne X: Przelicz 3 m na cm; Jaki dzien tygodnia 2024-01-01",
                        "Zapisz rutyne X: Uruchom rutyne Przeglad; Sprawdz duplikaty kluczy w pliku Config.json"):
                with self.subTest(cmd):self.assertEqual(self.send(cmd),r.BAD)
        self.assertEqual(r.stored(self.state.chat),"{}")
    def test_name_conflict_replace_and_delete(self):
        self.send(SAVE);raw=r.stored(self.state.chat)
        self.assertIn("już istnieje",self.send(SAVE.replace("Przeglad","PRZEGLAD")))
        self.assertEqual(r.stored(self.state.chat),raw)
        self.assertIn("Zapisałem rutynę",self.send(SAVE.replace("Zapisz","Zastap").replace("Cena","Nazwa")))
        self.assertIn("Kolumna Nazwa",self.send(RUN))
        self.assertIn("Usunąłem rutynę",self.send(DROP))
        self.assertEqual(self.send(RUN),r.MISSING)
    def test_scope_and_strict_stored_type(self):
        self.send(SAVE);other=self.root/"other";other.mkdir()
        state=State(Workspace(other),self.db,object())
        self.assertEqual(state.chat.send(RUN)["answer"],r.MISSING)
        raw=json.loads(r.stored(self.state.chat))
        project=next(iter(raw));raw[project]["przeglad"][2][0]="shell"
        corrupt=json.dumps(raw,separators=(",",":"))
        self.db.db.execute("UPDATE chat_options SET value=? WHERE name=?",(corrupt,r.KEY))
        with patch.object(self.w,"path",side_effect=AssertionError("unexpected file read")):
            self.assertEqual(self.send(RUN),r.BAD)
        self.assertEqual(r.stored(self.state.chat),corrupt)
    def test_neutral_route(self):
        self.assertIsNone(r.request("Czy można zapisać rutynę?"))
        self.assertIsNone(r.request("Nie uruchamiaj rutyny"))
