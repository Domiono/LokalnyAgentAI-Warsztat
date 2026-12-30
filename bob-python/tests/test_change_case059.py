from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import gui
import example_memory059 as cases
import function_probe059 as probe
from agent import Workspace,Memory

SOURCE="def average(x, y):\r\n    return x + y / 2\r\n"
REPAIR=SOURCE.replace("x + y / 2","(x + y) / 2.0")
SAVE="Zapisz testy w math.py dla 8 i 2 wynik 9 oraz 4 i 6 wynik 5 oraz 0 i 2 wynik 1"
ASK="Powtórz testy poprawki"
PLAN="Popraw średnią z dwóch liczb w pliku math.py"
EDIT="Popraw wynik testu w math.py dla 8 i 2 z 9 na 5"


class ChangeCase(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root=Path(td.name)
        self.file=self.root/"math.py"
        self.file.write_bytes(SOURCE.encode())
        self.start()

    def start(self):
        self.state=gui.State(Workspace(self.root), Memory(str(self.root/"sample.db")), object())
        self.addCleanup(self.state.m.db.close)
        self.chat=self.state.chat
        self.project=self.chat.project_key()

    def raw(self):
        return self.chat.db.execute("SELECT value FROM chat_options WHERE name=?",(cases.KEY,)).fetchone()[0]

    def say(self,s):
        return self.chat.send(s)["answer"]

    def test_equal_counts_different_failures(self):
        self.assertIn("Zaliczone 2/3",self.say(SAVE))
        raw=self.raw()
        self.assertIn("po zmianie 5/5",self.say(PLAN))
        report=self.say(ASK)
        self.assertIn("Plik 2/3, poprawka 2/3. Naprawione próby: 1. Utracone: 1.",report)
        self.assertIn("psuje próby nr 1.",report)
        self.assertEqual(self.raw(),raw)
        self.assertIn("Poprawiłem wynik jednego testu w math.py. Zaliczone 1/3.",self.say(EDIT))
        raw=self.raw()
        before=cases.checked(raw)[cases.key(self.project,"math.py")]
        self.assertEqual(before[2],4)
        after=self.say(ASK)
        self.assertIn("Plik 1/3, poprawka 3/3. Naprawione próby: 2. Utracone: 0.",after)
        self.assertNotIn("Uwaga!",after)
        self.assertEqual(self.raw(),raw)
        self.assertEqual(self.file.read_bytes(),SOURCE.encode())
        self.start()
        self.assertEqual(self.raw(),raw)
        status=self.say("Pokaż testy w math.py")
        self.assertIn("8 i 2 → 5 (niepotwierdzony)",status)
        self.assertIn("0 i 2 → 1 (wcześniej zaliczony)",status)

    def test_precise_old_value_and_scope(self):
        self.say(SAVE)
        raw=self.raw()
        for q in [EDIT.replace("z 9","z 8"),EDIT.replace("8 i 2","2 i 8"),EDIT.replace("8 i 2","8")]:
            self.assertEqual(self.say(q),cases.MISMATCH)
        self.assertEqual(self.say(EDIT.replace("na 5","na 9")),cases.UNCHANGED)
        self.assertEqual(self.raw(),raw)
        self.file.write_bytes(SOURCE.replace("average","ratio").encode())
        self.assertEqual(self.say(EDIT),cases.CHANGED)
        self.assertEqual(self.raw(),raw)
        data=cases.request(EDIT)[2]
        self.assertEqual(cases.apply(raw,cases.digest("other"),"change","math.py",data,SOURCE),(cases.MISSING,None))
        self.assertEqual(cases.apply("[]",self.project,"change","math.py",data,SOURCE),(cases.CORRUPT,None))

    def test_no_accidental_note_or_execution(self):
        self.say(SAVE)
        raw=self.raw()
        for q in (EDIT+" i inne",EDIT.replace("math.py","../math.py"),EDIT.replace("math.py","private_key.py"),
                  EDIT.replace("z 9",""),EDIT.replace("na 5","na 0.0000001"),EDIT+" oraz 4 i 6 z 5 na 7"):
            self.assertEqual(self.say(q),cases.REPLACE_HELP)
            self.assertNotIn(q,self.chat.history()[-2]["content"])
        self.assertEqual(self.raw(),raw)
        self.assertFalse(self.state.w.pending)

    def test_one_argument_polish_decimals(self):
        question="Proszę zmień wynik testu w pliku case.py dla -1,5 z -2,5 na -1,5."
        mode,path,ex=cases.request(question)
        fun="def same(x):\n    return x"
        _,raw=cases.apply("{}",self.project,"save",path,[(-1.5,-2.5)],fun)
        answer,new=cases.apply(raw,self.project,mode,path,ex,fun)
        self.assertIn("Zaliczone 1/1",answer)
        self.assertEqual(cases.checked(new)[cases.key(self.project,path)][2],1)

    def test_stale_file_or_database(self):
        self.say(SAVE)
        raw=self.raw()
        with patch.object(cases,"read_bytes",side_effect=[SOURCE.encode(),REPAIR.encode()]):
            self.assertEqual(self.say(EDIT),cases.STALE)
        self.assertEqual(self.raw(),raw)
        real=cases.apply
        def conflict(*a,**kw):
            result=real(*a,**kw)
            with self.chat.db:
                self.chat.db.execute("UPDATE chat_options SET value=? WHERE name=?",("{}",cases.KEY))
            return result
        with patch.object(cases,"apply",side_effect=conflict):
            self.assertEqual(self.say(EDIT),cases.STALE)
        self.assertEqual(self.raw(),"{}")

    def test_stale_draft_during_comparison(self):
        self.say(SAVE)
        self.say(PLAN)
        raw=self.raw()
        real=cases.compare
        def changed(*a):
            answer=real(*a)
            self.state.w.pending.clear()
            return answer
        with patch.object(cases,"compare",side_effect=changed):
            self.assertEqual(self.say(ASK),probe.STALE)
        self.assertEqual(self.raw(),raw)

    def test_full_twelve_examples_mask(self):
        for path,body in (("cost.py","def f(a,b):\n    return a + b"),
                          ("sum.gd","extends RefCounted\nfunc f(a: int,b: int) -> int:\n    return a + b")):
            saved=[(i,1,i+1) for i in range(12)]
            _,raw=cases.apply("{}",self.project,"save",path,saved,body)
            for i in range(12):
                req=cases.request(f"Popraw wynik testu w {path} dla {i} i 1 z {i+1} na 999")
                ans,data=cases.apply(raw,self.project,*req,body)
                self.assertIn("Zaliczone 11/12",ans)
                self.assertEqual(cases.checked(data)[cases.key(self.project,path)][2],4095^(1<<i))
            report=cases.compare(raw,self.project,path,body,body.replace("a + b","a - b"))
            self.assertIn("Utracone: 12.",report)
            self.assertIn("nr 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12.",report)
