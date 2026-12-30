import tempfile,unittest
from pathlib import Path
from errorrepair_fixture060 import FILES,EXPECTED
from error_repair060 import repair,request,BAD,CHANGED
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
class TestErrorRepair(unittest.TestCase):
 def test_exact(self):
    self.assertEqual(repair(FILES["b.py"],2,None,"File missing","b.py")[0],EXPECTED)
    self.assertIn('push_error("File missing")',repair(FILES["a.gd"],3,"Brak pliku","File missing","a.gd")[0])
    for s,path,l,old,new in [(FILES["c.py"],"c.py",1,None,"File missing"),(FILES["b.py"],"b.py",2,"wrong","File missing"),(FILES["b.py"],"b.py",2,None,'bad"'),('x = """\nprint("Brak pliku")\n"""\n',"a.py",2,None,"File missing")]:
        with self.assertRaises((ValueError,SyntaxError)):repair(s,l,old,new,path)
    self.assertEqual(request("Zmień ten komunikat na „File missing”"),(None,"File missing"))
 def sample(self,d):
    for k,v in FILES.items():(d/k).write_bytes(v.encode())
    state=State(Workspace(d),Memory(":memory:"),NoModel());self.addCleanup(state.m.db.close);return state
 def test_approval(self):
    with tempfile.TemporaryDirectory() as t:
        d=Path(t);state=self.sample(d)
        state.chat.send("Znajdź komunikat błędu Brak pliku w projekcie")
        state.chat.send("Pokaż miejsce 2")
        r=state.chat.send("Zmień ten komunikat na „File missing”")
        self.assertIn("Przygotowałem zmianę komunikatu w b.py, wiersz 2",r["answer"])
        self.assertEqual((d/"b.py").read_bytes(),FILES["b.py"].encode())
        key=next(iter(state.w.pending));state.w.apply(key)
        self.assertEqual((d/"b.py").read_bytes(),EXPECTED.encode())
        self.assertEqual((d/"a.gd").read_bytes(),FILES["a.gd"].encode());self.assertEqual((d/"c.py").read_bytes(),FILES["c.py"].encode())
 def test_hold(self):
    with tempfile.TemporaryDirectory() as t:
        d=Path(t);state=self.sample(d)
        self.assertEqual(state.chat.send("Zmień ten komunikat na „File missing”")["answer"],BAD)
        state.chat.send("Znajdź komunikat błędu Brak pliku w projekcie");state.chat.send("Pokaż miejsce 4")
        self.assertEqual(state.chat.send("Zmień ten komunikat na „File missing”")["answer"],BAD)
        state.chat.send("Znajdź komunikat błędu Brak pliku w projekcie");state.chat.send("Pokaż miejsce 2")
        (d/"b.py").write_bytes(FILES["b.py"].encode()+b"# changed\n")
        self.assertEqual(state.chat.send("Zmień ten komunikat na „File missing”")["answer"],CHANGED)
        self.assertFalse(state.w.pending)
