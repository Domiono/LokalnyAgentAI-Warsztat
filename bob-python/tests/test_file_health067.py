import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui,file_health067 as a,natural_read_plan066 as plan
from agent import Workspace,Memory
from measurement_follow_fixture067 import FILES as BASE
FILES={**BASE,"a/duplicate.png":BASE["Obraz.png"],"b/duplicate.png":BASE["Obraz.png"],"sub/unique.png":BASE["Obraz.png"],"Broken.png":b"bad"}
class NoModel:
 def complete(self,*arg):raise AssertionError
class Health(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():p=self.root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_type_aware_and_followup(self):
  for q,part in [("Sprawdź plik Obraz.png","PNG: 320"),("Czy plik Dzwiek.wav jest poprawny?","WAV PCM"),("Co możesz mi powiedzieć o pliku Pack.zip?","ścieżki ryzykowne 1"),("Czy z plikiem Miasto.glb wszystko w porządku?","GLB 2.0"),("Przeanalizuj plik Config.json","Powtórzone klucze"),("Sprawdź plik Dane.csv","rekordy danych 2")]:
   r=self.send(q);self.assertIn(part,r);self.assertIn(a.SCOPE,r)
  self.assertIn("rekordy danych 2",self.send("A w pliku Dane.csv?"))
 def test_find_unique_and_resolve_duplicate_without_extra_confirmation(self):
  self.assertIn("sub/unique.png",self.send("Sprawdź plik unique.png"))
  with patch.object(plan.artifact.png_info052,'run',side_effect=AssertionError):
   self.assertIn("Znalazłem kilka",self.send("Sprawdź plik duplicate.png"))
  with patch.object(plan.artifact.png_info052,'run',wraps=plan.artifact.png_info052.run) as called:
   r=self.send("Wybierz drugi plik");self.assertIn("b/duplicate.png",r);self.assertEqual(called.call_count,1);self.assertEqual(called.call_args.args[1],"b/duplicate.png")
  self.assertIn("PNG: 320",self.send("A w pliku Obraz2.png?"))
  self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
 def test_stale_duplicate_and_mixed_and_invalid(self):
  self.send("Sprawdź plik duplicate.png");p=self.root/"c/duplicate.png";p.parent.mkdir();p.write_bytes(BASE["Obraz.png"])
  self.assertIn("Lista plików zmieniła się",self.send("Wybierz drugi plik"))
  with patch.object(plan.artifact.png_info052,'run',side_effect=AssertionError):
   self.assertEqual(self.send("Sprawdź plik Obraz.png i usuń Config.json"),a.HOLD)
  self.assertIn("Nie potwierdziłem odczytu",self.send("Sprawdź plik Broken.png"))
  self.assertEqual(self.send("Sprawdź plik ../Obraz.png"),a.HOLD)
 def test_integrated_natural_plan(self):
  r=self.send("Najpierw sprawdź plik Obraz.png, potem sprawdź plik Dzwiek.wav");self.assertIn("PNG: 320",r);self.assertIn("WAV PCM",r)
