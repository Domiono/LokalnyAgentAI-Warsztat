import tempfile,unittest
from pathlib import Path
from errorloc_fixture060 import FILES
from error_locations060 import request,selection,BAD,CHANGED,MISSING
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
class TestErrorLocations(unittest.TestCase):
 def test_requests(self):
    self.assertEqual(request("Czy możesz mi znaleźć komunikat błędu „Brak pliku” w projekcie?"),"Brak pliku")
    self.assertEqual(request("Znajdź komunikat błędu Brak pliku w projekcie"),"Brak pliku")
    self.assertEqual(selection("Pokaż drugi wynik z projektu"),2)
    self.assertEqual(selection("Pokaż miejsce 2"),2)
    self.assertIsNone(request("Usuń komunikat Brak pliku w projekcie"))
 def sample(self,d):
    for k,v in FILES.items():(d/k).write_bytes(v.encode())
    state=State(Workspace(d),Memory(":memory:"),NoModel());self.addCleanup(state.m.db.close);return state
 def test_chat(self):
    with tempfile.TemporaryDirectory() as t:
        d=Path(t);state=self.sample(d)
        r=state.chat.send("Czy możesz mi znaleźć komunikat błędu „Brak pliku” w projekcie?")
        for x in ("Znalezione miejsca komunikatu w kodzie: 2","1. a.py:3","2. b.py:5"):self.assertIn(x,r["answer"])
        self.assertNotIn("c.py",r["answer"]);self.assertNotIn("password",r["answer"])
        r=state.chat.send("Pokaż drugi wynik z projektu");self.assertIn("Wybrane miejsce 2, wiersz komunikatu 5",r["answer"]);self.assertIn("5: status = 'Brak pliku'",r["answer"])
        r=state.chat.send("Pokaż kolejne wiersze");self.assertIn("10: retry = 2",r["answer"])
        self.assertEqual({k:(d/k).read_bytes() for k in FILES},{k:v.encode() for k,v in FILES.items()})
 def test_changed(self):
    with tempfile.TemporaryDirectory() as t:
        d=Path(t);state=self.sample(d)
        r=state.chat.send("Pokaż miejsce 2");self.assertEqual(r["answer"],MISSING)
        state.chat.send("Znajdź komunikat błędu Brak pliku w projekcie")
        (d/"b.py").write_text(FILES["b.py"]+"new = 1\n")
        r=state.chat.send("Pokaż miejsce 2");self.assertEqual(r["answer"],CHANGED)
        r=state.chat.send("Znajdź komunikat błędu token w projekcie");self.assertEqual(r["answer"],BAD)
