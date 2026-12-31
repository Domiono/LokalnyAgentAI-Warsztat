import tempfile,unittest
from agent import Workspace,Memory
import gui,chat_table065 as c
class NoModel:
 def complete(self,*arg):raise AssertionError
class TableChat(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.m=Memory(":memory:");self.state=gui.State(Workspace(self.t.name),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_local_table_summary_and_comparison(self):
  self.assertIn("2 pełnych rekordów",self.send("Dane do analizy: miesiac;przychod;koszt | Styczen;100;25 | Luty;55,5;12,5"))
  self.assertIn("Suma: 155,5; średnia: 77,75; minimum: 55,5; maksimum: 100",self.send("Podsumuj kolumnę przychod z wklejonej tabeli"))
  self.assertIn("suma koszt: 37,5; różnica pierwszej minus druga: 118",self.send("Porównaj sumy kolumn przychod i koszt z wklejonej tabeli"))
  self.assertIn("Nie znalazłem",self.send("Podsumuj kolumnę brak z wklejonej tabeli"))
  self.assertIn("Suma: 37,5",self.send("Podsumuj kolumnę koszt z wklejonej tabeli"))
  context=self.state.chat.history(context_only=True);self.assertNotIn("Styczen",str(context));self.assertNotIn("155,5",str(context))
 def test_malformed_and_ambiguous_fail_entire_table(self):
  for bad in ["miesiac;przychod | a;10 | b;", "miesiac;a;A | x;10;12", "miesiac;kwota | x;1,000.22", "miesiac;kwota | x;=2+2", "miesiac;kwota | x;12 | x;34","miesiac;a;b | x;1", "miesiac;kwota | x;34 | y;35;36"]:
   self.assertEqual(self.send("Dane do analizy: "+bad),c.BAD,bad)
  self.assertEqual(self.send("Podsumuj kolumnę kwota z wklejonej tabeli"),c.HOLD)
 def test_multiline_tabular_and_reset(self):
  self.assertIn("3 pełnych rekordów",self.send("Dane do analizy:\nmiesiac\twynik\na\t5\nb\t-3\nc\t1"))
  self.assertIn("Suma: 3; średnia: 1",self.send("Podsumuj kolumne wynik z wklejonych danych"))
  self.state.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
  self.assertEqual(self.send("Podsumuj kolumne wynik z wklejonych danych"),c.HOLD)
