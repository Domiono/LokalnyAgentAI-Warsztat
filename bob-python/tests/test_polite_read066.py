import tempfile,unittest
from pathlib import Path
import gui,polite_read066 as p
from agent import Workspace,Memory
from polite_read_fixture066 import FILES,QUESTIONS,MIXED
class NoModel:
 def complete(self,*arg):raise AssertionError("deterministic local route called model")
class Polite(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_distinct_held_out_actual_requests(self):
  for t,wanted in QUESTIONS:
   with self.subTest(t=t):
    ans=self.send(t);self.assertIn(wanted,ans)
    self.assertEqual(self.state.chat.history()[-2]["content"],t)
  self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},FILES)
 def test_mixed_never_executes_or_writes(self):
  for t in MIXED:
   with self.subTest(t=t):
    self.assertEqual(self.send(t),p.HOLD)
    self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},FILES)
    self.assertFalse(self.state.w.pending);self.assertFalse(self.state.w.groups)
 def test_reject_negated_capability_hypothetical_and_literal(self):
  for t in ("Nie chciałbym, żebyś sprawdził plik Dane.csv","Czy potrafisz sprawdzić plik Dane.csv?","Chciałbym, żebyś usunął plik Dane.csv","Czy możesz sprawdzić\nplik Dane.csv", "Przykładowo: czy możesz sprawdzić plik Dane.csv?", "Czy możesz sprawdzić hipotetycznie plik Dane.csv"):
   with self.subTest(t=t):self.assertEqual(p.normalize(t),(t,False))
  self.assertEqual(p.normalize("Mam prośbę: sprawdź SHA-256 pliku Folder/Case_Name.csv, proszę?"),("Sprawdź SHA-256 pliku Folder/Case_Name.csv",False))
  self.assertEqual(p.normalize("Czy mógłbyś porównać archiwa A.zip i Poprawki.zip?"),("Porównaj archiwa A.zip i Poprawki.zip?",False))
  self.assertEqual(p.normalize("Czy mógłbyś porównać archiwa A.zip i Zmien.zip?"),("Porównaj archiwa A.zip i Zmien.zip?",False))
