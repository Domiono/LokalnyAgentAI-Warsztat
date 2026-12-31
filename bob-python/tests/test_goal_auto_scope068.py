"""Actual State: unique scoped metadata target selection, no tool before proof."""
import tempfile,unittest,os,json
from pathlib import Path
from unittest.mock import patch
import gui,goal_flow068 as g,natural_read_plan066 as legacy
from agent import Workspace,Memory
from measurement_follow_fixture067 import FILES
class NoModel:
 def complete(self,*arg):raise AssertionError("No model authority")
class AutoScope(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  self.files={"folder/Real.csv":FILES["Dane.csv"],"Config.json":FILES["Config.json"],"Grafika.png":FILES["Obraz.png"],"note.txt":b"Not requested"}
  for p,b in self.files.items():x=self.root/p;x.parent.mkdir(parents=True,exist_ok=True);x.write_bytes(b)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,q):
  with patch("research.run",side_effect=AssertionError("no network")),patch("public_web.read",side_effect=AssertionError("no network"),create=True):return self.state.action("chat_send",{"text":q})["answer"]
 def test_unseen_goals_pick_only_unique_exact_types(self):
  for q,n in [("Sprawdź, czy w wybranym projekcie pliki CSV i JSON są poprawne",2),("Jakie wymiary mają pliki PNG z tego folderu?",1),("Jakie są sumy kontrolne CSV i JSON w tym projekcie?",2)]:
   with self.subTest(q=q):
    out=self.send(q);self.assertIn(f"{n}/{n} ma odczyt",out);self.assertIn("Wybrałem po jednym pliku",out);self.assertNotIn("Podaj nazwy",out)
    a=self.state.chat.last_anchor();self.assertEqual(len(a[g.AUTO_FIELD]),n)
  self.assertEqual(self.files,{p:(self.root/p).read_bytes() for p in self.files})
 def test_ambiguity_before_any_tool_then_manual_scope(self):
  (self.root/"Inny.csv").write_bytes(self.files["folder/Real.csv"])
  with patch.object(legacy,"step_report",side_effect=AssertionError("premature read")):
   out=self.send("Chciałbym poznać poprawność plików CSV i JSON w bieżącym projekcie")
   self.assertIn("Nie znalazłem jednoznacznego",out);self.assertIn("Podaj dokładne nazwy",out)
  out=self.send("folder/Real.csv i Config.json");self.assertIn("2/2 ma odczyt",out);self.assertNotIn(g.AUTO_FIELD,self.state.chat.last_anchor())
 def test_incomplete_metadata_budget_no_tool(self):
  deep=self.root/"a/b/c/d/e";deep.mkdir(parents=True);(deep/"hidden.csv").write_bytes(b"not read")
  with patch.object(legacy,"step_report",side_effect=AssertionError("premature read")):
   self.assertIn("Nie znalazłem jednoznacznego",self.send("Sprawdź poprawność plików CSV i JSON w wybranym projekcie"))
 def test_no_scope_and_count_not_autoselected(self):
  with patch.object(g,"unique_types",side_effect=AssertionError("no authorized inventory")):
   self.assertIn("Podaj nazwy",self.send("Chciałbym wiedzieć, czy moje pliki CSV i JSON są poprawne"))
   self.assertIn("Podaj nazwy",self.send("Sprawdź dwa pliki CSV w tym projekcie"))
 def test_exact_resume_holds_inventory_drift_before_reads(self):
  (self.root/"Config.json").write_bytes(b'{"missing":')
  out=self.send("Sprawdź poprawność plików CSV i JSON w tym projekcie");self.assertIn("1/2 ma odczyt",out)
  (self.root/"Drift.json").write_bytes(self.files["Config.json"]);(self.root/"Config.json").write_bytes(self.files["Config.json"])
  with patch.object(legacy,"step_report",side_effect=AssertionError("drift must hold")):self.assertEqual(self.send("Wznów plan"),g.RETRY)
  (self.root/"Drift.json").unlink()
  with patch.object(legacy,"step_report",wraps=legacy.step_report) as called:
   self.assertIn("2/2 ma odczyt",self.send("Wznów plan"));self.assertEqual(called.call_count,1);self.assertEqual(called.call_args.args[1][1][0][0],"json")
 def test_private_and_symlink_not_eligible(self):
  (self.root/"token.csv").write_bytes(b"private not read");(self.root/"kody_dostepowe.json").write_bytes(b"private not read")
  try:(self.root/"Link.csv").symlink_to(self.root/"folder/Real.csv")
  except OSError:pass # actual platforms may disallow creating symlinks
  with patch.object(legacy,"step_report",wraps=legacy.step_report) as called:
   out=self.send("Sprawdź, czy pliki CSV i JSON z wybranego projektu są poprawne");self.assertIn("2/2 ma odczyt",out)
   paths=[x.args[1][1][0][1][0] for x in called.call_args_list];self.assertEqual(set(paths),{"folder/Real.csv","Config.json"})
 def test_cancel_before_metadata_scan_no_content(self):
  import research_stop059
  events=[]
  with research_stop059.observe(events.append,lambda:True),patch.object(g.os,"walk",side_effect=AssertionError("cancelled scan")),patch.object(legacy,"step_report",side_effect=AssertionError("cancelled read")):
   answer=self.send("Sprawdź poprawność plików CSV i JSON w tym projekcie");self.assertIn("Przerwałem przegląd metadanych",answer)
  self.assertIn({"research_active":True},events);self.assertIn({"research_active":False},events)
 def test_advice_capability_and_format_questions_never_auto_read(self):
  for q in ("Czy format JSON i CSV jest poprawny w tym projekcie?", "Sprawdź, czy program obsługuje format JSON i CSV w tym projekcie", "Czy warto używać plików PNG w tym projekcie i jakie rozdzielczości wyglądają naturalnie?", "Czy mogę sprawdzić pliki CSV i JSON w wybranym projekcie?"):
   raw=g.interpret(q);self.assertFalse(g.auto_scope(q,raw),q)
  for q in ("Sprawdź, czy program obsługuje format JSON i CSV w tym projekcie", "Czy warto używać plików PNG w tym projekcie i jakie rozdzielczości wyglądają naturalnie?", "Czy mogę sprawdzić pliki CSV i JSON w wybranym projekcie?"):
   self.assertIsNone(g.interpret(q),q)
  with patch.object(g,"auto_inventory",side_effect=AssertionError("no file intent")),patch.object(legacy,"step_report",side_effect=AssertionError("no file read")):
   # Conceptual format question may ask for names, never select/read a file.
   self.assertIn("Podaj nazwy",self.send("Czy format JSON i CSV jest poprawny w tym projekcie?"))
 def test_untrusted_metadata_path_names_not_auto_selected(self):
  for bad in ("newline\nname.csv", "quoted'file.csv", "markup<name>.csv", "folder /Real.csv"):
   self.assertFalse(g.auto_lexical(bad),bad)
  self.assertTrue(g.auto_lexical("folder/Żółć test.csv"))
  # The only eligible looking CSV is a metadata name containing a control.
  # It must never become a tool input. Windows disallows creating it, so
  # the portable lexical assertion above always runs.
  (self.root/"folder/Real.csv").unlink()
  try:(self.root/"newline\nname.csv").write_bytes(self.files["folder/Real.csv"])
  except OSError:pass
  with patch.object(legacy,"step_report",side_effect=AssertionError("unsafe metadata path read")):
   self.assertIn("Nie znalazłem jednoznacznego",self.send("Sprawdź poprawność plików CSV i JSON w tym projekcie"))
 def test_mixed_and_external_goal_never_enumerates(self):
  with patch.object(g,"unique_types",side_effect=AssertionError("unauthorized inventory")),patch.object(legacy,"step_report",side_effect=AssertionError("unauthorized read")):
   for q in ("Sprawdź pliki CSV i JSON w tym projekcie i usuń błędy", "Sprawdź pliki CSV i JSON w tym projekcie i wyślij wyniki na GitHub"):
    self.assertIn("Nie rozpocząłem planu",self.send(q))
