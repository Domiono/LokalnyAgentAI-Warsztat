from pathlib import Path
import tempfile
import unittest

from agent import Memory,Workspace
import bounded_repair052 as repair
import function_probe059 as probe
import gui

BAD="def average(x, y):\r\n    return x + y / 2\r\n"
GOOD=BAD.replace("x + y / 2","(x + y) / 2.0")


class ProbeTests(unittest.TestCase):
    def test_examples(self):
        for text in ("Bob, przetestuj funkcję w pliku Kalk.py dla 12 i 8 wynik 10 oraz -8 i 2 ma dać -3",
                     "Sprawdz funkcje w Kalk.py dla 12 i 8 -> 10; -8 i 2 => -3",
                     "Testuj funkcję Kalk.py dla 12 i 8 oczekuję 10 oraz -8 i 2 powinno być -3."):
            kind,path,rows=probe.request(text)
            self.assertEqual((kind,path),("file","Kalk.py"))
            self.assertEqual(probe.check(path,GOOD,rows),(2,[]))
            self.assertEqual(probe.check(path,BAD,rows)[0],0)
        self.assertEqual(probe.request("Przetestuj poprawkę dla -1,5 → -3,25"),
                         ("patch",None,[((-1.5,),-3.25)]))
        self.assertIsNone(probe.request("Nie testuj poprawki dla 2 wynik 3"))
        self.assertIsNone(probe.request("Przetestuj funkcję w pliku demo.py"))
        for tail in ("1 2","2 wynik 1 czy 2", "1->2;"*13,"1e2->100","1/2->1"):
            self.assertEqual(probe.request("testuj poprawke dla "+tail)[0],"help")

    def test_allow_list(self):
        for code in ("x) + (y","__import__('os')", "2 * 1e9", "2 ** 7", "x or y", "x.bit_length()",
                     "print(x)", "2(3)", "eval(y)", "x.__class__", "x * 999999999999","x / 0",
                     "(x + y", "x / (y - y)", "x if y else 2", "x // y","min(x,y,1)", "maxi(x,y)",
                     "10++20", "0x12", "001", "z", "- "*24+"x", "("*17+"x"+")"*17,
                     "1+"*1000+"3", "x ; y","x\nprint(x)","x\x00","x # comment", "x\n    return 3"):
            with self.subTest(code=code[:40]), self.assertRaises(ValueError):
                probe.check("game.py",BAD.replace("x + y / 2",code), [((5,2),1)])
        for src in ("def def(x):\n return x", "import a\n"+BAD,"@abc\n"+BAD, BAD.replace("x, y","x, x"),
                    BAD.replace("def","async def")," "+BAD, "def min(v):\n return v", BAD.replace("y):","y=2):")):
            with self.assertRaises(ValueError):
                probe.check("game.py",src,[((3,4),2)])
        for path in ("../a.py", "x/.git/t.py", "/root.py", "oauth_token.py", "private_key.gd","bad.js","a//b.py"):
            self.assertFalse(probe.safe(path))

    def test_numbers_and_integer_division(self):
        gd="extends RefCounted\nfunc half(value: int) -> int:\n    return value / 2\n"
        self.assertEqual(probe.check("x.gd",gd,[((-5,),-2),((3,),1)]),(2,[]))
        self.assertEqual(probe.check("x.py","def half(x):\n    return x / 2",[((-5,),-2.5)]),(1,[]))
        for test in ([((),1)], [((4,2),2)], [((3.5,),2)]):
            with self.assertRaises(ValueError):
                probe.check("x.gd",gd,test)
        self.assertEqual(probe.check("x.py",GOOD,[((2.3,1.9),2.1)]),(1,[]))
        self.assertEqual(probe.fmt(-0.),"0")
        self.assertEqual(probe.fmt(51.5),"51,5")

    def test_measures_real_patch(self):
        self.assertIn("po zmianie 5/5",probe.verify("mean","x.py",BAD,GOOD))
        with self.assertRaises(ValueError):
            probe.verify("mean","x.py",BAD,GOOD.replace("2.0","3.0"))
        with self.assertRaises(ValueError):
            probe.verify("mean","x.py",GOOD,GOOD)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"price.gd"
            p.write_text("extends RefCounted\nfunc rabat(c: float, d: float) -> float:\n    return c * (1-d)\n")
            w=Workspace(td)
            _,desc=repair.prepare(w,("percent","price.gd"))
            self.assertIn("po zmianie 5/5",desc)

    def test_proposal_preserves_source_newlines(self):
        for newline in (b"\n",b"\r\n"):
            for terminal in (True,False):
                with self.subTest(newline=newline,terminal=terminal),tempfile.TemporaryDirectory() as td:
                    original=newline.join([b"extends RefCounted",b"func opacity(n: float) -> float:",b"    return n"])
                    if terminal:
                        original+=newline
                    p=Path(td)/"light.gd"
                    p.write_bytes(original)
                    w=Workspace(td)
                    patch,_=repair.prepare(w,("alpha","light.gd"))
                    self.assertEqual(p.read_bytes(),original)
                    w.apply(patch["proposal"])
                    self.assertEqual(p.read_bytes(),original.replace(b"return n",b"return clampf(n, 0.0, 1.0)"))

    def test_chat_draft_does_not_save_or_replace_pending(self):
        with tempfile.TemporaryDirectory() as td:
            state=gui.State(Workspace(td),Memory(":memory:"),object())
            p=Path(td)/"math.py"
            p.write_bytes(BAD.encode())
            send=lambda text:state.chat.send(text)["answer"]
            examples=" dla 12 i 8 wynik 10 oraz 4 i 2 wynik 3"
            command="Przetestuj poprawkę"+examples
            self.assertEqual(send(command),probe.NO_PATCH)
            self.assertIn("wynik 16, oczekiwano 10",send("Przetestuj funkcję w pliku math.py"+examples))
            fix="Popraw średnią z dwóch liczb w pliku math.py"
            self.assertIn("po zmianie 5/5",send(fix))
            self.assertIn("zapisz lub odrzuć",send(fix))
            self.assertIn("Testy wyrażenia 2/2",send(command))
            self.assertIn("Testy wyrażenia 0/2",send("Przetestuj funkcję w pliku math.py"+examples))
            self.assertEqual(len(state.w.pending),1)
            key=next(iter(state.w.pending))
            self.assertEqual(state.w.pending[key]["text"],GOOD)
            self.assertEqual(p.read_bytes(),BAD.encode())
            p.write_bytes(BAD.replace("\r","").encode())
            self.assertEqual(send(command),probe.STALE)
            with self.assertRaises(ValueError):
                state.w.apply(key)
            p.write_bytes(BAD.encode())
            state.w.apply(key)
            self.assertEqual(p.read_bytes(),GOOD.encode())
            self.assertIn("Testy wyrażenia 2/2",send("Przetestuj funkcję w pliku math.py"+examples))
            state.m.db.close()


if __name__=="__main__":
    unittest.main()
