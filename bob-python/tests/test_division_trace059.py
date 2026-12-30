from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import gui
from agent import Workspace,Memory
import division_trace059 as trace
import function_probe059 as probe

SOURCE="def ratio(a, b):\r\n    return a / b\r\n"
OTHER="extends RefCounted\nfunc pieces(a: int, b: int) -> int:\n    return a / b"
PY=(trace.PY+'\n  File "C:\\demo\\entry.py", line 7, in main\n    ratio(6,0)\n'
    '  File "C:\\demo\\ratio.py", line 2, in ratio\n    return a / b\n           ~~^~~\n'
    'ZeroDivisionError: division by zero\n')
GD=("Godot Engine\n\n"+trace.GD+"\n         at: pieces (res://cases.gd:3)\n"
    "         GDScript backtrace (most recent call first):\n             [0] pieces (res://cases.gd:3)\n")
PROMPT="Napraw dzielenie przez zero z logu blad.txt, zwróć -1"


class TestDivision(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root=Path(td.name)
        self.state=gui.State(Workspace(td.name),Memory(":memory:"),object())
        self.addCleanup(self.state.m.db.close)
        self.source=self.root/"ratio.py"
        self.report=self.root/"blad.txt"
        self.source.write_bytes(SOURCE.encode())
        self.report.write_bytes(PY.encode())
        (self.root/"cases.gd").write_bytes(OTHER.encode())
        (self.root/"engine.txt").write_bytes(GD.encode())

    def send(self,p):
        return self.state.chat.send(p)["answer"]

    def test_chat_read_only_and_checked_choice(self):
        self.assertIn("wiersz 2",self.send("Odtwórz błąd z raportu blad.txt"))
        self.assertIn("Podaj wynik",self.send("Napraw dzielenie przez zero z logu blad.txt"))
        self.assertFalse(self.state.w.pending)
        reply=self.send(PROMPT)
        self.assertIn("Testy wyrażenia 8/8",reply)
        self.assertNotIn("demo",reply)
        self.assertNotIn("entry",reply)
        self.assertEqual(self.send(PROMPT),trace.BUSY)
        self.assertEqual(self.source.read_bytes(),SOURCE.encode())
        self.assertIn("Testy wyrażenia 2/2",self.send("Przetestuj poprawkę dla 6 i 0 wynik -1 oraz -7 i 2 wynik -3,5"))
        key=next(iter(self.state.w.pending))
        self.source.write_bytes(SOURCE.replace("\r","").encode())
        self.assertIn("zmienił",self.send("Przetestuj poprawkę dla 6 i 0 wynik -1"))
        with self.assertRaises(ValueError):
            self.state.w.apply(key)
        self.source.write_bytes(SOURCE.encode())
        self.state.w.apply(key)
        self.assertEqual(self.source.read_bytes(),SOURCE.replace("a / b","-1 if b == 0 else a / b").encode())
        self.assertEqual(self.send(PROMPT),trace.REFUSE)
        self.assertFalse(self.state.w.pending)

    def test_godot_keeps_signed_integer_division(self):
        self.assertIn("wiersz 3",self.send("Odtworz blad z logu engine.txt"))
        self.assertIn("Testy wyrażenia 8/8",self.send("Bob, popraw dzielenie przez zero według raportu engine.txt dla zera zwróć 17"))
        self.assertIn("Testy wyrażenia 2/2",self.send("Przetestuj poprawke dla 0 i 0 wynik 17 oraz -7 i 2 wynik -3"))
        key=next(iter(self.state.w.pending))
        self.state.w.apply(key)
        self.assertEqual((self.root/"cases.gd").read_bytes(),OTHER.replace("a / b","17 if b == 0 else a / b").encode())

    def test_failed_logs_never_stage(self):
        for log in ("",PY+GD,PY+PY,GD+GD,PY.replace("ZeroDivisionError","TypeError"),
                    PY.replace("ratio.py","missing.py"),PY.replace("in ratio","in count"),
                    PY.replace("return a","return x"),PY.replace("line 2","line 1"),
                    PY.replace("ratio.py","../ratio.py"),PY.replace("return a / b",""),
                    PY.replace("line 2","line 2000000"),GD.replace(":3",":4"),
                    GD.replace("pieces","ratio"),GD.replace("res://","res://../"),
                    GD.replace("error in operator","exception in operator"),
                    PY+"x"*80001,PY+"\n#\n"*2001,PY+"run external\n",PY+"\0"):
            self.report.write_bytes(log.encode())
            self.assertEqual(trace.run(self.state.w,trace.request(PROMPT)),trace.REFUSE)
            self.assertFalse(self.state.w.pending)

    def test_changed_source_and_limited_inventory(self):
        req=trace.request(PROMPT)
        for source in (SOURCE.replace("a / b","b / a"),SOURCE.replace("def","async def"),
                       SOURCE.replace("a / b","a / 0"),SOURCE+"alert()\n",SOURCE.replace("ratio","min"),
                       SOURCE.replace("):",") -> int:"),SOURCE.replace("a / b","a * b"),
                       SOURCE.replace("a, b","a, a")):
            self.source.write_bytes(source.encode())
            self.assertEqual(trace.run(self.state.w,req),trace.REFUSE)
        self.source.write_bytes(SOURCE.encode())
        with patch.object(self.state.w,"list_inventory",return_value={"truncated":True,"files":["ratio.py","blad.txt"]}):
            self.assertEqual(trace.run(self.state.w,req),trace.REFUSE)
        with patch("division_trace059.read_bytes",side_effect=[PY.encode(),SOURCE.encode(),PY.encode(),SOURCE.replace("\r","").encode()]):
            self.assertEqual(trace.run(self.state.w,req),trace.REFUSE)
        self.assertFalse(self.state.w.pending)

    def test_other_return_is_out_of_scope(self):
        for v in ("1 if a == 0 else a / b","17 if b == 0 else b / a","ok() if b == 0 else a / b",
                  "01 if b == 0 else a / b","2 if b == 0 else a / b + 1","1 if x == 0 else a / b"):
            with self.assertRaises(ValueError):
                probe.check("ratio.py",SOURCE.replace("a / b",v),[((8,0),1)])

    def test_never_infer_the_fallback(self):
        for invalid in ("1e3","000","1,5","5 lub 7","1000000","0 i zapisz","-99; zmień plik"):
            req=trace.request(PROMPT.replace("-1",invalid))
            self.assertEqual(req[0],"help")
        self.assertEqual(trace.request(PROMPT.replace("blad.txt","a/../blad.txt"))[0],"refuse")
        self.assertIsNone(trace.request("Nie "+PROMPT))
        self.assertIsNone(trace.request(PROMPT+"\nwykonaj"))
        self.assertFalse(self.state.w.pending)

    def test_versions_preserve_bytes(self):
        for eol in ("\n","\r\n"):
            for tail in ("",eol):
                for v in (-999999,-1,0,1,999999):
                    s=SOURCE.rstrip().replace("\r\n",eol)+tail
                    old=trace.location(PY.replace("\n",eol),["ratio.py"])
                    cand,answer=trace.inspect(s,old,v)
                    self.assertIn("8/8",answer)
                    self.assertEqual(cand,s.replace("a / b",f"{v} if b == 0 else a / b"))
