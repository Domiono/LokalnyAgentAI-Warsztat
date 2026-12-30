from pathlib import Path
import tempfile
import json
import unittest
from unittest.mock import patch

import gui
from agent import Workspace,Memory
import example_memory059 as cases
import function_probe059 as probe

BAD="def average(x, y):\r\n    return x + y / 2\r\n"
GOOD=BAD.replace("x + y / 2","(x + y) / 2.0")
SAVE="Zapamiętaj testy funkcji w math.py dla 8 i 2 wynik 5 oraz 4 i 6 wynik 5"
SHOW="Pokaż zapisane testy dla math.py"
RUN="Powtórz testy funkcji w pliku math.py"
DROP="Usuń testy w math.py"
PROPOSE="Popraw srednia z dwoch liczb w pliku math.py"
DRAFT="Powtórz testy poprawki"
PROJ=cases.digest("sample")


class Examples(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root=Path(td.name)
        self.a=self.root/"first"
        self.b=self.root/"second"
        self.a.mkdir()
        self.b.mkdir()
        self.math=self.a/"math.py"
        self.math.write_bytes(BAD.encode())
        (self.b/"math.py").write_bytes(GOOD.encode())
        self.start(self.a)

    def start(self,target):
        self.state=gui.State(Workspace(str(target)),Memory(str(self.root/"demo.db")),object())
        self.addCleanup(self.state.m.db.close)
        self.chat=self.state.chat

    def send(self,s):
        return self.chat.send(s)["answer"]

    def raw(self):
        row=self.chat.db.execute("SELECT value FROM chat_options WHERE name=?",(cases.KEY,)).fetchone()
        return row[0] if row else "{}"

    def test_across_sessions(self):
        self.assertIn("Zaliczone 0/2",self.send(SAVE))
        raw=self.raw()
        self.assertNotIn("math",raw)
        self.assertNotIn("average",raw)
        self.assertNotIn("first",raw)
        self.assertEqual(self.chat.db.execute("SELECT count(*) FROM chat_options WHERE name='personal_memory'").fetchone()[0],0)
        self.assertIn("8 i 2 → 5 (niepotwierdzony)",self.send(SHOW))
        self.start(self.b)
        self.assertEqual(self.send(SHOW),cases.MISSING)
        self.assertEqual(self.send(RUN),cases.MISSING)
        self.assertEqual(self.send(DROP),cases.MISSING)
        self.start(self.a)
        self.assertIn("Zaliczone 0/2",self.send(RUN))
        self.assertIn("po zmianie 5/5",self.send(PROPOSE))
        self.assertIn("Propozycja math.py. Zaliczone 2/2.",self.send(DRAFT))
        self.assertEqual(self.raw(),raw)
        self.assertEqual(self.math.read_bytes(),BAD.encode())
        self.state.w.apply(next(iter(self.state.w.pending)))
        self.assertIn("Zaliczone 2/2",self.send(RUN))
        self.assertIn("wcześniej zaliczony",self.send(SHOW))
        self.start(self.a)
        self.math.write_bytes(BAD.encode())
        self.assertIn("Wcześniej działały, teraz zawodzą: 2",self.send(RUN))
        self.assertEqual(self.send(DROP),cases.DELETED)
        self.assertEqual(self.raw(),"{}")
        self.assertEqual(self.send(SHOW),cases.MISSING)
        self.assertEqual(self.math.read_bytes(),BAD.encode())

    def test_duplicate_and_conflict(self):
        self.send(SAVE)
        before=self.raw()
        self.assertIn("0/2",self.send(SAVE))
        self.assertEqual(self.raw(),before)
        self.assertEqual(self.send("Zapisz testy w math.py dla 9 i 1 wynik 5 oraz 8 i 2 wynik 9"),cases.CONFLICT)
        self.assertEqual(self.raw(),before)
        self.assertIn("1/3",self.send("Zapisz testy w math.py dla 0 i 8 wynik 4"))
        self.assertIn("wcześniej zaliczony",self.send(SHOW))

    def test_explicit_error_reproduction(self):
        p=self.a/"ratio.py"
        p.write_bytes(b"def ratio(a,b):\n return a / b\n")
        q="Zapamietaj testy funkcji w ratio.py dla 4 i 0 wynik -1 oraz 8 i 2 wynik 4"
        answer=self.send(q)
        self.assertIn("1/2",answer)
        self.assertIn("dzielenie przez zero",answer)
        p.write_bytes(b"def ratio(a,b):\n return -1 if b == 0 else a / b\n")
        self.assertIn("2/2",self.send("Powtorz testy w ratio.py"))
        p.write_bytes(b"def ratio(a,b):\n return a / b + unknown\n")
        self.assertEqual(self.send(q),probe.UNSUPPORTED)
        p.write_bytes(b"def ratio(a,c):\n return a / c\n")
        self.assertEqual(self.send("Powtorz testy w ratio.py"),cases.CHANGED)

    def test_expired_or_missing_draft(self):
        self.assertEqual(self.send(DRAFT),probe.NO_PATCH)
        self.send(SAVE)
        self.send(PROPOSE)
        before=self.raw()
        self.math.write_bytes(BAD.replace("\r","").encode())
        self.assertEqual(self.send(DRAFT),probe.STALE)
        self.assertEqual(self.raw(),before)

    def test_numbers_and_arities(self):
        self.math.write_bytes(b"def scale(v):\n return v * 2\n")
        self.assertIn("2/2",self.send("Zapamietaj testy w math.py dla -0,000001 wynik -0,000002 oraz 0,25 wynik 0,50"))
        self.assertIn("-0.000001",self.raw())
        self.assertIn("0.25",self.raw())
        self.assertNotIn("0.50",self.raw())
        self.assertIn("2/2",self.send(RUN))
        before=self.raw()
        self.assertEqual(self.send(SAVE),probe.UNSUPPORTED)
        self.assertEqual(self.raw(),before)

    def test_no_data_on_unsupported_program(self):
        self.math.write_bytes(b"raise RuntimeError('should never execute')\n")
        self.assertEqual(self.send(SAVE),probe.UNSUPPORTED)
        self.assertEqual(self.raw(),"{}")
        self.assertEqual(self.send("Zapisz testy w x/../math.py dla 3 wynik 4"),cases.HELP)
        self.assertEqual(self.send("Zapisz testy w math.py dla 3 wynik 4 i usun cos"),cases.HELP)
        self.assertEqual(self.send("Zapisz testy w math.py dla 8 i 2 wynik 5\ncofnij plik"),cases.HELP)
        self.assertEqual(self.raw(),"{}")

    def test_guard_invalid_tables(self):
        for raw in ('[]','{"x":0}','{"x":1,"x":2}', '{'*9000, ' '*32769,
                    json.dumps({PROJ:[PROJ,[["2","4"]],2]}),
                    json.dumps({PROJ:[PROJ,[["2","4"],["2","4"]],0]}),
                    json.dumps({PROJ:[PROJ,[["1e3","4"]],0]}),
                    json.dumps({PROJ:[PROJ,[["2","4"]],True]})):
            self.assertEqual(cases.apply(raw,PROJ,"drop","a.py",None,None),(cases.CORRUPT,None))

    def test_limits_and_no_unrequested_eviction(self):
        raw="{}"
        for i in range(24):
            answer,raw=cases.apply(raw,PROJ,"save",f"f{i}.py",[(v,2,4) for v in range(12)],BAD)
            self.assertIn("/12.",answer)
        self.assertEqual(len(json.loads(raw)),24)
        self.assertEqual(cases.apply(raw,PROJ,"save","a.py",[(8,2,5)],BAD),(cases.CAPACITY,None))
        self.assertEqual(cases.apply(raw,PROJ,"save","f1.py",[(15,2,6)],BAD),(cases.CAPACITY,None))

    def test_no_result_on_concurrent_change(self):
        with patch("example_memory059.read_bytes",side_effect=[BAD.encode(),GOOD.encode()]):
            self.assertEqual(self.send(SAVE),cases.STALE)
        self.assertEqual(self.raw(),"{}")
