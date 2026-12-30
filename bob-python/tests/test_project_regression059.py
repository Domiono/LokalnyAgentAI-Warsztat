from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory,Workspace
from gui import State
import example_memory059 as mem
import project_regression059 as reg

A="def add(x,y):\r\n    return x + y\r\n"
B="extends RefCounted\nfunc diff(a: int,b: int) -> int:\n    return a - b"
C="Powtórz wszystkie zapisane testy projektu"


class ProjectTests(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        home=patch.object(Path,"home",return_value=Path(td.name))
        home.start()
        self.addCleanup(home.stop)
        self.root=Path(td.name)
        self.a=self.root/"add.py"
        self.b=self.root/"diff.gd"
        self.a.write_bytes(A.encode())
        self.b.write_bytes(B.encode())
        self.mem=Memory(":memory:")
        self.addCleanup(self.mem.db.close)
        self.w=Workspace(td.name)
        self.state=State(self.w,self.mem,object())
        self.send=lambda message:self.state.chat.send(message)["answer"]
    def store(self):
        return self.state.chat.db.execute("SELECT value FROM chat_options WHERE name=?",(mem.KEY,)).fetchone()[0]
    def seed(self):
        self.assertIn("Zaliczone 1/2",self.send("Zapisz testy w add.py dla 2 i 3 wynik 6 oraz 4 i 6 wynik 10"))
        self.assertIn("Zaliczone 2/2",self.send("Zapisz testy w diff.gd dla 2 i 3 wynik -1 oraz 2 i 2 wynik 0"))

    def test_strict_scope(self):
        for s in [C,"Proszę sprawdź regresję w zapisanych testach!","Bob, powtorz zapisane testy projektu"]:
            self.assertTrue(reg.request(s))
        for s in ["Nie "+C,"Powtórz testy w math.py",C+" i zatwierdź","Powtórz wszystkie testy"]:
            self.assertFalse(reg.request(s))

    def test_first_regression_not_alphabetical(self):
        self.assertEqual(self.send(C),reg.EMPTY)
        self.seed()
        self.assertIn("3/4. Wcześniej działały, teraz zawodzą: 0.",self.send(C))
        self.b.write_bytes(B.replace("a - b","a + b").encode())
        answer=self.send(C)
        self.assertIn("1/4. Wcześniej działały, teraz zawodzą: 2.",answer)
        self.assertTrue(answer.splitlines()[1].startswith("diff.gd — 0/2."))
        self.assertIn("Powtórz testy w diff.gd",answer)
        self.assertEqual(self.a.read_bytes(),A.encode())
        self.assertFalse(self.w.pending)
        for t in ["add.py","diff.gd","return x","extends"]:
            self.assertNotIn(t,self.store())

    def test_only_stored_files_and_not_proposals(self):
        self.seed()
        (self.root/"ignored.py").write_bytes(b"unexpected")
        self.w.propose("add.py",A.replace("x + y","x * y"))
        read=reg.read_bytes
        calls=[]
        def record(w,p):
            calls.append(p)
            return read(w,p)
        with patch.object(reg,"read_bytes",side_effect=record):
            self.assertIn("3/4",self.send(C))
        self.assertEqual(sorted(calls),["add.py","add.py","diff.gd","diff.gd"])
        self.assertEqual(len(self.w.pending),1)
        self.assertIn("2 i 3 → 6 (niepotwierdzony)",self.send("Pokaż testy w add.py"))

    def test_success_and_rollback(self):
        self.seed()
        self.a.write_bytes(A.replace("x + y","x * y").encode())
        self.assertIn("3/4. Wcześniej działały, teraz zawodzą: 1.",self.send(C))
        self.a.write_bytes(A.encode())
        reply=self.send(C)
        self.assertIn("3/4. Wcześniej działały, teraz zawodzą: 1.",reply)
        self.assertIn("add.py — 1/2. Utracone wyniki: 1.",reply)

    def test_signature_or_invalid_file_keeps_all_flags(self):
        self.seed()
        old=self.store()
        self.a.write_bytes(A.replace("x + y","x * y").encode())
        for data in [B.replace("diff","other").encode(),b"\x80",b"x"*80001]:
            self.b.write_bytes(data)
            self.assertEqual(self.send(C),reg.UNREAD)
            self.assertEqual(old,self.store())

    def test_inventory_and_bytes_must_be_stable(self):
        self.seed()
        old=self.store()
        self.a.write_bytes(A.replace("x + y","x * y").encode())
        with patch.object(self.w,"list_inventory",return_value={"files":[],"truncated":True}):
            self.assertEqual(self.send(C),reg.PARTIAL)
        with patch.object(self.w,"list_inventory",return_value={"files":["add.py","add.py"],"truncated":False}):
            self.assertEqual(self.send(C),reg.PARTIAL)
        with patch.object(reg,"inventory",side_effect=[["add.py"],["diff.gd"]]):
            self.assertEqual(self.send(C),reg.STALE)
        with patch.object(reg,"read_bytes",side_effect=[self.a.read_bytes(),B.encode(),A.encode()]):
            self.assertEqual(self.send(C),reg.STALE)
        self.assertEqual(old,self.store())

    def test_cross_project_corruption_and_deleted_files(self):
        self.seed()
        other=self.root/"secondary"
        other.mkdir()
        (other/"add.py").write_bytes(A.encode())
        self.state.w=Workspace(other)
        self.assertEqual(self.send(C),reg.EMPTY)
        self.state.w=self.w
        self.a.unlink()
        self.b.unlink()
        self.assertEqual(self.send(C),reg.EMPTY)
        self.mem.db.execute("UPDATE chat_options SET value='{' WHERE name=?",(mem.KEY,))
        self.mem.db.commit()
        self.assertEqual(self.send(C),mem.CORRUPT)
        self.assertEqual(self.store(),"{")

    def test_rank_truncation(self):
        items=[("x"+str(i)+".gd",12,12,0) for i in range(23)]+[("z.py",3,12,7)]
        text=reg.summary(items)
        self.assertIn("279/288",text)
        self.assertEqual(text.count(" — "),8)
        self.assertIn("z.py",text.splitlines()[1])
