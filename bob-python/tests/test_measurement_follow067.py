import tempfile,unittest,hashlib
from pathlib import Path
from unittest.mock import patch
import gui,measurement_follow067 as m,natural_read_plan066 as plan
from agent import Workspace,Memory
from polite_read_fixture066 import FILES as BASE
FILES={**BASE,"Obraz2.png":BASE["Obraz.png"],"Miasto2.glb":BASE["Miasto.glb"]}
class NoModel:
 def complete(self,*arg):raise AssertionError
class Measurements(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_natural_png_followup_and_chain(self):
  self.assertIn("PNG: 320",self.send("Jakie wymiary ma Obraz.png?"))
  with patch.object(plan.artifact.png_info052,'run',wraps=plan.artifact.png_info052.run) as called:
   r=self.send("A w pliku Obraz2.png?")
   self.assertIn("Kontynuuję ten sam rodzaj pomiaru",r);self.assertEqual(called.call_count,1);self.assertEqual(called.call_args.args[1],"Obraz2.png")
  self.assertIn("PNG: 320",self.send("Sprawdź tak samo plik Obraz.png"))
  self.assertIn(m.BAD,self.send("A w pliku Config.json?"))
 def test_ambiguity_glb_selected(self):
  self.assertIn("Rozmiar GLB",self.send("Jaki rozmiar ma Miasto.glb?"))
  self.send("2")
  with patch.object(plan.artifact.glb_summary053,'run',wraps=plan.artifact.glb_summary053.run) as called:
   r=self.send("A w przypadku pliku Miasto2.glb?")
   self.assertIn("Kontynuuję ten sam rodzaj pomiaru",r);self.assertEqual(called.call_count,1);self.assertEqual(called.call_args.args[1],"Miasto2.glb")
 def test_multiple_measures_and_mixed_no_read(self):
  self.send("Jakie wymiary oraz sumę kontrolną ma Obraz.png?")
  r=self.send("A w pliku Obraz2.png?")
  self.assertIn("PNG: 320",r);self.assertIn(hashlib.sha256(FILES["Obraz2.png"]).hexdigest(),r)
  with patch.object(plan.artifact.png_info052,'run',side_effect=AssertionError):
   self.assertIn(m.BAD,self.send("Sprawdź tak samo plik Obraz.png i usuń Config.json"))
  self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
 def test_explicit_legacy_uses_old_safe_tool(self):
  self.send("Podsumuj kolumnę Cena w pliku Dane.csv")
  self.assertIn("Suma: 30",self.send("Sprawdź tak samo plik Dane.csv"))
 def test_missing_and_context_reset(self):
  self.assertIn(m.HOLD,self.send("Sprawdź tak samo plik Obraz.png"))
  self.send("Jakie wymiary ma Obraz.png?")
  self.send("Możesz przeszukiwać internet")
  self.assertIn(m.HOLD,self.send("Sprawdź tak samo plik Obraz2.png"))
