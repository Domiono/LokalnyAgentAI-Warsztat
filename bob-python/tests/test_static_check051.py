import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
from static_check051 import requested
class StaticCheck(unittest.TestCase):
 def test_no_model_real_source_and_full_json(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);files={"bad.json":'{"a":1} trailing',"nonstandard.json":'{"a":NaN}',"good.json":'{"a":[1,true,null,-0.2e+2]}',"bad.py":"def broken(\n","angle.gd":"extends RefCounted\nfunc turn_angle(angle: float, change: float) -> float:\n    return (angle + change) % 360\n"}
   for path,source in files.items():(root/path).write_text(source)
   m=Memory(":memory:");s=State(Workspace(root),m,PhotoOnlyModel())
   for name,expected in [("bad.json","Błąd składni"),("nonstandard.json","Nieprawidłowa"),("good.json","Składnia poprawna"),("bad.py","Błąd składni"),("angle.gd","Rozpoznany błąd składni")]:
    r=s.action("chat_send",{"text":"Sprawdź składnię pliku "+name});self.assertIn(expected,r["answer"]);self.assertFalse(r["proposals"]);self.assertEqual((root/name).read_text(),files[name])
   r=s.action("chat_send",{"text":"Sprawdź składnię ../bad.json"});self.assertIn("Nie udało się odczytać",r["answer"]);m.db.close()
 def test_explicit_intent(self):
  self.assertEqual(requested("Sprawdź składnię pliku 'config files/settings.json'"),"config files/settings.json")
  self.assertIsNone(requested("napisz poradnik sprawdź składnię pliku a.py"))
