import tempfile,unittest,hashlib
from pathlib import Path
import gui
from agent import Workspace,Memory
import readonly_follow065 as a
class NoModel:
    def complete(self,*arg):raise AssertionError
class ReadonlyFollow(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
        self.files={"a.csv":b"nazwa,cena,netto\na,12,10\nb,18,15\n","b.csv":b"nazwa,cena,netto\nc,2,1\nd,3,2\n"}
        for n,b in self.files.items():(self.root/n).write_bytes(b)
        self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
    def tearDown(self):
        self.m.db.close();self.t.cleanup()
    def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
    def test_chain_and_bytes(self):
        self.assertIn("Suma: 30",self.send("Podsumuj kolumnę cena w pliku a.csv"))
        self.assertIn("Suma: 5",self.send("A w pliku b.csv?"))
        self.assertIn("Suma: 3",self.send("A kolumna netto?"))
        self.assertIn("Suma: 25",self.send("A plik a.csv?"))
        self.assertEqual({n:(self.root/n).read_bytes() for n in self.files},self.files)
    def test_hash_no_old_expected(self):
        expected=hashlib.sha256(self.files["a.csv"]).hexdigest()
        self.assertIn("Zgodna",self.send("Sprawdź SHA-256 pliku a.csv z "+expected))
        r=self.send("A plik b.csv?")
        self.assertIn(hashlib.sha256(self.files["b.csv"]).hexdigest(),r)
        self.assertNotIn("podaną sumą",r)
    def test_no_context_unknown_change(self):
        self.assertEqual(self.send("A plik b.csv?"),a.HOLD)
        self.send("Podsumuj kolumnę cena w pliku a.csv")
        self.assertEqual(self.send("A plik b.json?"),a.BAD)
        self.assertEqual(self.send("A plik b.csv?"),a.HOLD)
    def test_outside_and_context_reset(self):
        self.send("Podsumuj kolumnę cena w pliku a.csv")
        self.assertEqual(self.send("A plik ../b.csv?"),a.BAD)
        self.send("Podsumuj kolumnę cena w pliku a.csv")
        self.send("A plik b.csv?")
        self.state.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
        self.assertEqual(self.send("A plik b.csv?"),a.HOLD)
    def test_not_replay_write(self):
        self.state.chat.add("user","Usuń plik a.csv");self.state.chat.result("Nie wykonuję",anchor={"kind":"project_read","project":self.state.chat.project_key()})
        self.assertEqual(self.send("A plik b.csv?"),a.HOLD)
        self.assertEqual((self.root/"b.csv").read_bytes(),self.files["b.csv"])
