from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from agent import Memory,Workspace
from gui import State
from routine_baseline_fixture065 import *
import routine_baseline065 as b
import project_routines065 as r

class Baseline(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup)
        home=patch.object(Path,"home",return_value=Path(td.name));home.start();self.addCleanup(home.stop)
        self.root=Path(td.name);self.csv=self.root/"Dane.csv";self.csv.write_bytes(CSV)
        self.conf=self.root/"Config.json";self.conf.write_bytes(JSON)
        self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
        self.state=State(self.w,self.db,object())
        self.send=lambda message:self.state.chat.send(message)["answer"]
    def init(self):
        self.assertIn("Zapisałem rutynę",self.send(SAVE))
        self.assertIn("2 kompletnych wyników",self.send(BASELINE))
    def test_derived_results_not_source_bytes(self):
        self.init();raw=b.stored(self.state.chat)
        self.assertNotIn("Kolumna",raw);self.assertNotIn("Dane.csv",raw);self.assertNotIn("Config.json",raw)
        self.csv.write_bytes(CSV_EQUIVALENT);self.conf.write_bytes(JSON_CHANGED)
        self.state=State(self.w,self.db,object())
        result=self.send(COMPARE)
        self.assertIn("Krok 1 (statystyki CSV): wynik bez zmian.",result)
        self.assertIn("Krok 2 (klucze JSON): wynik zmieniony.",result)
        self.assertIn("JSON: 0.",result)
        self.assertEqual(self.csv.read_bytes(),CSV_EQUIVALENT);self.assertEqual(self.conf.read_bytes(),JSON_CHANGED)
        self.assertEqual(b.stored(self.state.chat),raw)
        self.assertFalse(self.w.pending)
    def test_invalid_is_not_change_or_improvement(self):
        self.init();raw=b.stored(self.state.chat)
        self.csv.write_bytes(CSV_INVALID)
        self.assertEqual(self.send(BASELINE),b.COMPLETE_FAIL)
        report=self.send(COMPARE)
        self.assertIn("Krok 1 (statystyki CSV): niepotwierdzony lub niepełny",report)
        self.assertIn("Krok 2 (klucze JSON): wynik bez zmian.",report)
        self.assertEqual(b.stored(self.state.chat),raw)
    def test_definition_change_blocks_before_read(self):
        self.init()
        self.assertIn("Zapisałem rutynę",self.send(SAVE.replace("Zapisz","Zastap").replace("Cena","Nazwa")))
        with patch.object(self.w,"path",side_effect=AssertionError("unexpected source read")):
            self.assertEqual(self.send(COMPARE),b.STALE)
    def test_scope_and_drop(self):
        self.init();other=self.root/"other";other.mkdir()
        state=State(Workspace(other),self.db,object());state.chat.send(SAVE)
        with patch.object(state.w,"path",side_effect=AssertionError("unexpected source read")):
            self.assertEqual(state.chat.send(COMPARE)["answer"],b.MISSING)
        self.assertIn("Usunąłem punkt odniesienia",self.send(REMOVE))
        self.assertEqual(self.send(COMPARE),b.MISSING)
    def test_only_real_complete_results(self):
        for kind,bad in (("hash","SHA-256 not measured"),("json","Nieprawidłowa składnia JSON"),
                         ("glb","GLB: potwierdzone wymiary prymitywów 1, niepotwierdzone 1, rozbieżne lub brak deklaracji min/max 0."),
                         ("csv","Kolumna A: liczby 1, puste 0, nieliczbowe 1, niezgodna liczba kolumn 0.\nSuma: 1.")):
            self.assertFalse(b.valid_result(kind,bad))
        self.assertTrue(b.valid_result("hash","SHA-256 (10 B): "+"a"*64+"\nNIEZGODNA z podaną sumą."))
        self.assertIsNone(b.request("Nie porównuj rutyny"))
