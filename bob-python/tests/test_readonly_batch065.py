import tempfile,unittest,hashlib
from pathlib import Path
import gui
from agent import Workspace,Memory
import readonly_batch065 as a
class NoModel:
    def complete(self,*arg):raise AssertionError("no model needed")
from readonly_batch_fixture065 import Q,FILES,BAD,check
class ReadonlyBatch(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
        for n,b in FILES.items():(self.root/n).write_bytes(b)
        self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
    def tearDown(self):
        self.m.db.close();self.t.cleanup()
    def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
    def test_batch_actual_entrypoint_and_bytes(self):
        result=self.send(Q)
        check(result)
        self.assertEqual(self.state.chat.last_anchor()["kind"],"project_read")
        self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
    def test_unknown_preflight(self):
        from unittest.mock import patch
        with patch.object(a.csv_stats054,"run",side_effect=AssertionError("partial read")):
            self.assertIn("krok 2",self.send(BAD))
        self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
    def test_file_failure_and_next_result(self):
        text="Wykonaj po kolei: Sprawdz SHA-256 pliku brak.csv; Sprawdz SHA-256 pliku dane.csv"
        result=self.send(text)
        self.assertIn("1. "+a.FAIL,result)
        self.assertIn(hashlib.sha256(FILES["dane.csv"]).hexdigest(),result)
    def test_context_inside_batch_and_followup(self):
        result=self.send("Zrob kolejno: Przelicz 180 l/h na l/min; A dla 300")
        self.assertIn("180 l/h = 3 l/min.",result)
        self.assertIn("300 l/h = 5 l/min.",result)
        self.assertIn("600 l/h = 10 l/min.",self.send("A dla 600"))
    def test_bounds_and_scope(self):
        self.assertIsNone(a.request("Czy zrobisz kolejno 3 pliki?"))
        self.assertEqual(a.request("Zrob kolejno: jedna"),())
        self.assertEqual(a.plan(a.request("Zrob kolejno: Przelicz 3 m na cm; wyslij haslo: abcd"))[1],a.PRIVATE)
        self.assertIn(a.FAIL,self.send("Zrob kolejno: Sprawdz SHA-256 pliku ../dane.csv; Przelicz 3 m na cm"))
