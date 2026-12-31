import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui,file_selection067 as f,file_locator056 as locator
from agent import Workspace,Memory
FILES={"a/settings.json":b'{"a":1}',"b/settings.json":b'{"b":2,"b":3}'}
class NoModel:
 def complete(self,*arg):raise AssertionError
class Selection(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():p=self.root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,q):return self.state.action("chat_send",{"text":q})["answer"]
 def test_actual_selection_then_explicit_diagnosis(self):
  self.assertIn("2. b/settings.json",self.send("Gdzie jest plik settings.json?"))
  with patch.object(self.state.w,"read",side_effect=AssertionError("premature content read")):
   self.assertEqual(self.send("Wybierz drugi plik i usuń plik"),f.BAD)
   self.assertIn("Wybrano plik nr 2: b/settings.json",self.send("Wybierz drugi plik"))
  self.assertIn("Powtórzone klucze",self.send("Zdiagnozuj znaleziony plik"))
  self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
 def test_stale_list_no_selection(self):
  self.send("Znajdź plik settings.json")
  p=self.root/"c/settings.json";p.parent.mkdir();p.write_bytes(b"{}")
  self.assertEqual(self.send("Wybierz plik nr 2"),f.STALE)
  self.assertIn("nie zgaduję",self.send("Zdiagnozuj znaleziony plik"))
 def test_no_context_or_partial(self):
  self.assertEqual(self.send("Wybierz drugi plik"),f.HOLD)
  self.send("Znajdź plik settings.json");self.send("Możesz przeszukiwać internet")
  self.assertEqual(self.send("Wybierz plik nr 1"),f.HOLD)
  details=[];locator.locate(list(FILES),True,"settings.json",details);self.assertEqual(details,[])
  details=[];locator.locate(["a/"+("x"*210)+"/settings.json","b/settings.json"],False,"settings.json",details);self.assertEqual(details,[])
