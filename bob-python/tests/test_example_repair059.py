from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
import example_repair059 as repair
import example_memory059 as mem

COST="# test\r\ndef fee(x,y):\r\n    return x + y + 7 \t\r\n"
SAMPLES=[(2,3,13),(4,5,27),(0,4,7)]
COMMAND="Dopasuj wzór w cost.py do zapisanych testów"
SAVE="Zapamiętaj testy w cost.py dla 2 i 3 wynik 13 oraz 4 i 5 wynik 27 oraz 0 i 4 wynik 7"
PROJECT="a"*64


def check(source, samples, path="cost.py"):
    raw=mem.apply("{}",PROJECT,"save",path,samples,source)[1]
    return repair.plan(raw,PROJECT,path,source)


class Repairs(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        home=patch.object(Path,"home",return_value=Path(td.name))
        home.start()
        self.addCleanup(home.stop)
        self.file=Path(td.name)/"cost.py"
        self.file.write_bytes(COST.encode())
        self.db=Memory(":memory:")
        self.addCleanup(self.db.db.close)
        self.w=Workspace(td.name)
        self.state=State(self.w,self.db,object())
        self.send=lambda message:self.state.chat.send(message)["answer"]

    def stage(self):
        self.assertIn("0/3",self.send(SAVE))
        self.assertIn("po zmianie 3/3",self.send(COMMAND))
        self.assertEqual(self.file.read_bytes(),COST.encode())
        self.assertEqual(len(self.w.pending),1)
        return next(iter(self.w.pending))

    def test_explicit_intent(self):
        for text in [COMMAND,"Bob, napraw funkcję w pliku cost.py według zapamiętanych przykładów.",
                     "Popraw wzor w cost.py na podstawie zapisanych testow"]:
            self.assertEqual(repair.request(text),"cost.py")
        for path in ["../secret.py","a//b.py",".a.py","key/token.py","raport.txt","/tmp/x.py"]:
            self.assertEqual(repair.request(COMMAND.replace("cost.py",path)),"")
        for text in ["Opowiedz o testach","Nie "+COMMAND,"Czy możesz podać przykład? "+COMMAND,COMMAND+" i zapisz"]:
            self.assertIsNone(repair.request(text))

    def test_approval_and_undo(self):
        key=self.stage()
        self.assertIn("Nie zastąpiłem",self.send(COMMAND))
        self.assertEqual(self.send("Powtórz testy poprawki").splitlines()[0],"Propozycja cost.py. Zaliczone 3/3.")
        self.state.action("apply",{"id":key})
        self.assertEqual(self.file.read_bytes(),COST.replace("x + y","x * y").encode())
        self.assertEqual(self.send(COMMAND),repair.OK)
        self.send("Cofnij ostatnią poprawkę")
        self.state.action("apply",{"id":next(iter(self.w.pending))})
        self.assertEqual(self.file.read_bytes(),COST.encode())

    def test_new_failure_blocks_commit(self):
        key=self.stage()
        self.send("Zapisz testy w cost.py dla 1 i 1 wynik 99")
        with self.assertRaisesRegex(ValueError,"Zmieniono testy"):
            self.state.action("apply",{"id":key})
        self.assertEqual(self.file.read_bytes(),COST.encode())

    def test_deleted_memory_blocks_commit_and_github_plan(self):
        key=self.stage()
        self.send("Usuń testy w cost.py")
        self.state.repo=object()
        for verb in ("apply","gh_plan_file"):
            with self.assertRaisesRegex(ValueError,"Zmieniono testy"):
                self.state.action(verb,{"id":key})
        self.assertEqual(self.file.read_bytes(),COST.encode())

    def test_only_line_endings_changed(self):
        key=self.stage()
        original=COST.replace("\r\n","\n").encode()
        self.file.write_bytes(original)
        with self.assertRaisesRegex(ValueError,"Zmieniono testy"):
            self.state.action("apply",{"id":key})
        self.assertEqual(self.file.read_bytes(),original)

    def test_lack_of_evidence(self):
        self.assertEqual(self.send(COMMAND),mem.MISSING)
        for samples in (SAMPLES[:2],[(1,1,1),(2,2,2),(3,3,3)],[(1,2,7),(4,0,7),(2,1,7)]):
            self.assertEqual(check(COST,samples),(repair.MORE,None))
        self.assertEqual(check(COST,[(2,3,13),(4,5,27),(0,4,9)]),(repair.NONE,None))
        self.assertEqual(check("def f(x,y):\n return x + y + y",[(2,3,2),(4,5,4),(0,4,0)]),(repair.MANY,None))
        self.assertEqual(repair.plan("x",PROJECT,"cost.py",COST),(mem.CORRUPT,None))

    def test_parentheses_and_gdscript(self):
        gd="extends RefCounted\nfunc fn(a: int,b: int) -> int:\n\treturn a + b * 3"
        actual=check(gd,[(2,3,15),(4,5,27),(0,4,12)],"span.gd")
        self.assertEqual(actual[1],gd.replace("a + b","(a + b)"))
        avg="def fn(a,b):\n  return a + b / 2"
        self.assertEqual(check(avg,[(8,2,5),(5,5,5),(0,3,1.5)])[1],avg.replace("a + b","(a + b)"))
        unit="def fn(a):\n  return a + 60"
        self.assertEqual(check(unit,[(2,120),(4,240),(-1,-60)])[1],unit.replace("+","*"))

    def test_never_run_or_construct_calls_and_division(self):
        for expr in ["a * b + 3","a + b / 4","a + b - 2","a + 9 * b + 10"]:
            for candidate in repair.candidates(expr):
                self.assertEqual(candidate.count("/"),expr.count("/"))
                self.assertNotIn("/ (",candidate)
        for expr in ["a / b","a / 0","max(a,b)","a + (b * 2)","a+"*9+"b","-a + b"]:
            with self.assertRaises(ValueError):
                list(repair.candidates(expr))
        self.send(SAVE)
        self.file.write_bytes(b"def fee(x,y):\n    return x+y\nraise Exception('no')\n")
        self.assertEqual(self.send(COMMAND),repair.BAD)
        self.assertFalse(self.w.pending)

    def test_distinct_changed_signature(self):
        self.send(SAVE)
        self.file.write_bytes(COST.replace("fee","different").encode())
        self.assertEqual(self.send(COMMAND),mem.CHANGED)
        self.assertFalse(self.w.pending)
