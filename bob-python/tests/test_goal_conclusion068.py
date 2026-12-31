"""Actual State: conclusions from verified historical checkpoint only."""
import tempfile,unittest,json
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,goal_flow068 as g,goal_conclusion068 as c,goal_contract068 as contract,natural_read_plan066 as legacy
from measurement_follow_fixture067 import FILES
class NoModel:
 def complete(self,*arg):raise AssertionError("no model authority")
class Conclusions(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,q):return self.state.action("chat_send",{"text":q})["answer"]
 def explain(self,q):
  with patch.object(legacy,"step_report",side_effect=AssertionError("no fresh content")),patch.object(g,"preflight",side_effect=AssertionError("no new preflight")),patch("research.run",side_effect=AssertionError("no network")):return self.send(q)
 def test_real_priority_and_repeated_context(self):
  self.assertIn("2/2 ma odczyt",self.send("Sprawdź Dane.csv i Config.json"))
  for q in ("Co z tego wynika?","Od czego zacząć?","Czy wszystko jest w porządku?"):
   r=self.explain(q);self.assertLess(r.index("Config.json"),r.index("Dane.csv"));self.assertIn("powtórzone klucze JSON: 1",r);self.assertIn("Odczytnik może",r);self.assertIn("nie sprawdzałem poprawności wartości",r);self.assertIn("Nie czytałem ponownie",r)
 def test_historical_no_current_claim_after_deleted_source(self):
  self.send("Sprawdź Obraz.png i Dzwiek.wav");(self.root/"Obraz.png").unlink();(self.root/"Dzwiek.wav").write_bytes(b"not original")
  r=self.explain("Jak to rozumieć?");self.assertIn("320 × 200",r);self.assertIn("próbki na granicy zakresu: 2",r);self.assertIn("nie dowód słyszalnego trzasku",r);self.assertIn("z czasu poprzedniego odczytu",r)
 def test_partial_never_converts_failed_step_to_verified(self):
  r=self.send("Sprawdź Pack.zip i Miasto.glb");self.assertIn("2/3 ma odczyt",r)
  r=self.explain("Czy widzisz jakiś problem?");self.assertIn("ryzykowne ścieżki 1",r);self.assertIn("Nie rozpakowuj",r);self.assertIn("Niepotwierdzone kroki: Miasto.glb (glb)",r);self.assertNotIn("potwierdzone wymiary prymitywów",r)
 def test_tampered_checkpoint_and_stale_scope(self):
  self.send("Sprawdź Dane.csv i Config.json")
  row=g.lifecycle.load(g.ChatStore(self.state.chat));row["reports"][1]["result"]["message"]=row["reports"][1]["result"]["message"].replace("JSON: 1.","JSON: 0.");row["reports"][1]["sha"]=contract.digest(row["reports"][1]["result"])
  g.ChatStore(self.state.chat).save(contract.canonical(row))
  self.assertEqual(self.explain("Co to oznacza?"),c.HOLD)
 def test_after_real_revision_and_family_selection(self):
  (self.root/"Broken.png").write_bytes(b"bad")
  self.assertIn("1/2 ma odczyt",self.send("Sprawdź Dane.csv i Broken.png"))
  self.assertIn("Zastąpię",self.send("Nie o to chodziło, sprawdź Obraz2.png zamiast Broken.png"))
  self.assertIn("2/2 ma odczyt",self.send("Tak"))
  r=self.explain("Co z tego wynika?");self.assertIn("Obraz2.png",r);self.assertNotIn("Broken.png",r)
  self.assertIn("Który sprawdzić",self.send("Dźwięk trzeszczy w tym projekcie"))
  self.assertIn("1/1 ma odczyt",self.send("1"))
  r=self.explain("Co to oznacza?");self.assertIn("Dzwiek.wav",r);self.assertNotIn("Dzwiek2.wav",r)
 def test_adversarial_extra_action_not_interpreted(self):
  for q in ("Co z tego wynika i popraw pliki","Co z tego wynika dla nowy.py","Jaki jest wynik meczu?","Wyślij wnioski na GitHub","Czy będzie padało?"):
   self.assertFalse(c.request(q),q)
if __name__=="__main__":unittest.main()
