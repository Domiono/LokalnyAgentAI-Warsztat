import tempfile,unittest
from pathlib import Path
from agent import Workspace
from symbol_find054 import run
from symbol_preview054 import preview,request
class Follow(unittest.TestCase):
 def test_bound(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"a.py";p.write_text('def Move():\n    token = "secretvalue"\n    return 3\ndef Move():\n    return 4\n')
   w=Workspace(d);details=[];r=run(w,"Move",details)
   self.assertIn("2. a.py:4",r);a={"kind":"project_read","project":"p","symbol_candidates":details}
   self.assertIn("Wybierz numer",preview(w,a,"p",0))
   self.assertIn("Nie ma takiego",preview(w,a,"p",3))
   one=preview(w,a,"p",1);self.assertIn("1: def Move()",one);self.assertIn("3:     return 3",one);self.assertIn("ukryto",one)
   self.assertNotIn("secretvalue",one);self.assertNotIn("return 4",one)
   self.assertIn("5:     return 4",preview(w,a,"p",2))
   self.assertIn("Najpierw",preview(w,a,"other",1))
   p.write_text(p.read_text()+"# changed")
   self.assertIn("Plik zmienił się",preview(w,a,"p",1))
 def test_phrase(self):
  self.assertEqual(request("Pokaż funkcję nr 2"),2)
  self.assertEqual(request("Pokaż tę funkcję"),0)
  self.assertIsNone(request("Pokaż funkcję Move"))
