from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
import example_repair059 as r
import example_memory059 as m

SRC="def price(x,y):\r\n    return x + x + y\r\n"
SEED="Zapisz testy w price.py dla 1 i 0 wynik 1 oraz 1 i 1 wynik 2 oraz 3 i 3 wynik 12"
ASK="Dopasuj wzór w price.py do zapisanych testów"
REPLY="Zapisz wynik 7 i dopasuj wzór"
PROJECT="a"*64


class Clarify(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        home=patch.object(Path,"home",return_value=Path(td.name))
        home.start()
        self.addCleanup(home.stop)
        self.file=Path(td.name)/"price.py"
        self.file.write_bytes(SRC.encode())
        self.db=Memory(":memory:")
        self.addCleanup(self.db.db.close)
        self.w=Workspace(td.name)
        self.state=State(self.w,self.db,object())
        self.send=lambda message:self.state.chat.send(message)["answer"]
    def ask(self):
        self.assertIn("0/3",self.send(SEED))
        answer=self.send(ASK)
        self.assertIn("Jaki powinien być wynik dla 2 i 3?",answer)
        self.assertNotIn("wynik 7",answer)
        self.assertFalse(self.w.pending)
        anchor=self.state.chat.last_anchor()
        self.assertNotIn("_args",anchor)
        self.assertNotIn("return",str(anchor))
        self.assertEqual(anchor["scope"],r.SCOPE)
    def test_exact_input(self):
        for s in ["Nie "+REPLY,REPLY+" i uruchom",REPLY.replace("7","x"),REPLY.replace("7","123456789"),"wynik 7"]:
            self.assertIsNone(r.answer_request(s))
        self.assertEqual(r.answer_request("Zapisz wynik -0,25 i dopasuj wzor."),-.25)
        self.assertEqual(r.answer_request(REPLY.replace("7","0")),0)
        self.assertEqual(self.send(REPLY),r.HOLD)
    def test_confirm_without_write(self):
        self.ask()
        self.assertIn("po zmianie 4/4",self.send(REPLY))
        self.assertEqual(self.file.read_bytes(),SRC.encode())
        key=next(iter(self.w.pending))
        self.assertIn("x * x + y",self.w.pending[key]["text"])
        self.assertIn("4/4",self.send("Powtórz testy poprawki"))
        self.state.action("apply",{"id":key})
        self.assertEqual(self.file.read_bytes(),SRC.replace("x + x","x * x").encode())
    def test_second_choice(self):
        self.ask()
        self.assertIn("po zmianie 4/4",self.send(REPLY.replace("7","8")))
        self.assertIn("x + x * y",next(iter(self.w.pending.values()))["text"])
    def test_none_correct(self):
        self.ask()
        answer=self.send(REPLY.replace("7","900"))
        self.assertIn("Zapisałem dodatkową próbę",answer)
        self.assertIn(r.NONE,answer)
        self.assertFalse(self.w.pending)
        self.assertIn("2 i 3 → 900",self.send("Pokaż testy w price.py"))
    def test_stale(self):
        self.ask()
        old=r.stored(self.state.chat)
        self.file.write_bytes(SRC.replace("\r\n","\n").encode())
        self.assertEqual(self.send(REPLY),r.HOLD)
        self.assertEqual(r.stored(self.state.chat),old)
        self.assertFalse(self.w.pending)
    def test_not_last_message(self):
        self.ask()
        self.send("Pokaż testy w price.py")
        self.assertEqual(self.send(REPLY),r.HOLD)
        self.assertFalse(self.w.pending)
    def test_memory_changed(self):
        self.ask()
        previous=self.state.chat.last_anchor()
        self.send("Zapisz testy w price.py dla 2 i 3 wynik 8")
        saved=r.stored(self.state.chat)
        self.assertEqual(r.resolve(self.state.chat,previous,7),r.HOLD)
        self.assertEqual(r.stored(self.state.chat),saved)
        self.assertFalse(self.w.pending)
    def test_equivalent_recipes_and_bounded_search(self):
        same="def f(x,y):\n return x + y + y"
        value=m.apply("{}",PROJECT,"save","a.py",[(2,3,2),(4,5,4),(0,4,0)],same)[1]
        answer,new=r.plan(value,PROJECT,"a.py",same)
        self.assertEqual((answer,new),(r.MANY,None))
        self.assertIsNone(r.distinguish("f.py",[same]*9,[]))
        self.assertIsNone(r.distinguish("f.py",[same]*2,[(n,n,n) for n in range(12)]))
