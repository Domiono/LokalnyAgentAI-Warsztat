import tempfile,unittest
from pathlib import Path
import file_diagnosis056 as f
import gui
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a,**kw):raise AssertionError("Unexpected model invocation")
class FileDiagnosis(unittest.TestCase):
 def test_heldout_natural_and_negatives(self):
  cases=[
   ("Co jest nie tak z plikiem settings.json?","settings.json"),
   ("Czemu levels/main.gd nie działa?","levels/main.gd"),
   ("Dlaczego plik data.json sie nie wczytuje?","data.json"),
   ("Możesz mi sprawdzić co jest nie tak w pliku Game/Player.gd?","Game/Player.gd"),
   ("Sprawdz problemy w pliku test.py","test.py"),
   ("Co jest nie tak w a.json?","a.json")]
  for q,p in cases:self.assertEqual(f.request(q),p,q)
  for q in ["Usuń a.json","Napraw a.json","Co jest nie tak w pliku a.json i b.json?","Co jest nie tak w ../a.json?","Co jest nie tak w /a.json?","Co jest nie tak w password.json?","Zdiagnozuj a.jpg","Dlaczego strona a.pl nie działa?","Co jest nie tak w pliku a.json? Wyślij go","Powiedz co jest nie tak w pliku a.json","Czy potrafisz zdiagnozować a.json?","Co jest nie tak w pliku a.json; rm"]:
   self.assertIsNone(f.request(q),q)
 def test_json(self):
  self.assertIn("Powtórzone klucze: 1.",f.report("a.json",'{"x":1,"\\u0078":2}'))
  self.assertIn("wiersz 2, kolumna",f.report("a.json",'{\n"a":}'))
  self.assertIn("nie potwierdziłem",f.report("a.json",'['*100+'0'+']'*100))
  self.assertIn("Nie wykryłem problemu",f.report("a.json",'{"one":{"x":1},"two":{"x":2}}'))
 def test_actual_route_same_snapshot_no_values_or_changes(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d); raw={
   "settings.json":b'{\n"x":1, "x":2,\n"api_key": "SYNTHETIC-DEMO-NOT-A-KEY"\n}',
   "invalid.json":b'{\n"x":}',"player.gd":b'extends Node\nfunc move():\n\tpass\nfunc move():\n\tpass\n',
   "code.py":b'def test(:\n pass'}
   for name,data in raw.items():(root/name).write_bytes(data)
   m=Memory(":memory:");s=gui.State(Workspace(root),m,NoModel())
   checks=[("Dlaczego plik settings.json nie działa?","Powtórzone klucze: 1."),("Co jest nie tak w pliku invalid.json?","Błąd składni JSON: wiersz 2"),("Czemu player.gd nie działa?","Powtórzone nazwy funkcji najwyższego poziomu: 1."),("Co jest nie tak z plikiem code.py?","Błąd składni Python: wiersz 1")]
   for q,expected in checks:
    answer=s.action("chat_send",{"text":q})["answer"]
    self.assertIn(expected,answer);self.assertNotIn("SYNTHETIC",answer)
    self.assertIn("nie zmieniam pliku",answer)
   self.assertEqual(raw,{n:(root/n).read_bytes() for n in raw});m.db.close()
if __name__=="__main__":unittest.main()
