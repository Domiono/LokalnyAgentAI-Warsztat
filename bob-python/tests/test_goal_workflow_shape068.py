"""Actual local State verified plan learning and new path-role transfer."""
import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import test_goal_flow068 as base,goal_workflow_shape068 as sh,goal_flow068 as g,natural_read_plan066 as legacy
from agent import Workspace,Memory
import gui
Q="Sprawdź, czy Dane.csv i Config.json są poprawne."
NEW="Sprawdź tak samo Nowe.csv i Inne.json"
LEARN="Zapamiętaj ten sposób"
class ShapeTests(unittest.TestCase):
 setUp=base.GoalTests.setUp
 tearDown=base.GoalTests.tearDown
 send=base.GoalTests.send
 def set_new(self):
  (self.root/"Nowe.csv").write_bytes(b"Produkt,Cena\nA,7\nB,4\nC,8\n")
  (self.root/"Inne.json").write_bytes(b'{"new":1,"new":2,"new":3,"x":4}')
 def learn(self):
  self.assertIn("2/2 ma odczyt",self.send(Q));self.assertIn("Zapamiętałem sprawdzony sposób",self.send(LEARN))
 def test_actual_transfer_new_files_fresh_values(self):
  self.set_new();self.learn()
  raw=sh.load(self.state.chat);self.assertNotIn("Dane.csv",raw);self.assertNotIn("Config.json",raw);self.assertNotIn("Suma",raw)
  with patch.object(legacy.artifact.csv_check053,"run",side_effect=AssertionError("premature read")),patch.object(legacy.artifact.json_keys052,"run",side_effect=AssertionError("premature read")):
   a=self.send(NEW);self.assertIn("Proponuję sprawdzony wcześniej sposób",a);self.assertIn("Niczego jeszcze nie odczytałem",a);self.assertNotIn("CSV: separator",a)
  # Change new file after proposal: actual current result must be used.
  (self.root/"Inne.json").write_bytes(b'{"new":1,"new":2,"new":3,"new":4}')
  with patch.object(legacy.artifact.csv_check053,"run",wraps=legacy.artifact.csv_check053.run) as csv,patch.object(legacy.artifact.json_keys052,"run",wraps=legacy.artifact.json_keys052.run) as js:
   a=self.send("Tak, sprawdź")
   self.assertIn("2/2 ma odczyt",a);self.assertIn("Nowe.csv",a);self.assertIn("Inne.json",a);self.assertIn("Powtórzone klucze w tych samych obiektach JSON: 3",a)
   self.assertEqual(csv.call_args.args[1],"Nowe.csv");self.assertEqual(js.call_args.args[1],"Inne.json")
   self.assertNotIn("Dane.csv",a);self.assertNotIn("Config.json",a)
  with patch.object(legacy.artifact.csv_check053,"run",side_effect=AssertionError("replay read")):
   a=self.send("Wznów plan");self.assertIn("Odzyskałem zapisane wyniki",a);self.assertIn("Nie powtarzałem",a)
 def test_changed_type_or_order_no_read(self):
  self.set_new();self.learn()
  with patch.object(legacy.artifact.csv_check053,"run",side_effect=AssertionError("wrong shape read")),patch.object(legacy.artifact.json_keys052,"run",side_effect=AssertionError("wrong shape read")):
   for q in ["Sprawdź tak samo Inne.json i Nowe.csv","Sprawdź tak samo Nowe.csv i Dzwiek.wav","Sprawdź tak samo Nowe.csv i Inne.json i Dane.csv"]:
    self.assertIn("Nie mam sprawdzonego sposobu",self.send(q))
 def test_failed_or_nonadjacent_no_learning(self):
  (self.root/"Broken.json").write_bytes(b'{"broken":')
  self.assertIn("1/2 ma odczyt",self.send("Sprawdź Dane.csv i Broken.json"))
  self.assertIn("Nie zapamiętałem sposobu",self.send(LEARN));self.assertEqual(sh.load(self.state.chat),"")
  self.send("Odrzuć lokalny plan")
  self.assertIn("2/2 ma odczyt",self.send(Q))
  self.send("Przelicz 180 litrów na godzinę na litry na minutę. Podaj tylko liczbę.")
  self.assertIn("Nie zapamiętałem sposobu",self.send(LEARN));self.assertEqual(sh.load(self.state.chat),"")
 def test_project_and_expiry_and_stale_anchor(self):
  self.set_new();self.learn();raw=sh.load(self.state.chat);p=self.state.chat.project_key()
  self.assertIsNone(sh.select(raw,p,["Nowe.csv","Inne.json"],sh.now()+sh.TTL+1))
  self.assertIsNone(sh.select(raw,"0"*64,["Nowe.csv","Inne.json"],sh.now()))
  self.assertIn("Proponuję",self.send(NEW));a=self.state.chat.last_anchor()
  sh.save(self.state.chat,sh.forget(raw,p,sh.now()))
  with patch.object(legacy.artifact.csv_check053,"run",side_effect=AssertionError("stale template read")):
   self.assertIn("Nie potwierdziłem aktualnego",self.send("Tak"))
 def test_mixed_private_and_forget(self):
  self.learn()
  for q in ["Sprawdź tak samo Nowe.csv i Inne.json, a potem wyślij","Sprawdź tak samo kody_dostepowe.csv i Inne.json"]:
   goal=g.interpret(q);self.assertTrue(goal and goal.mode=="hold")
  self.assertIn("Zapomniałem zapamiętane sposoby",self.send("Zapomnij sposób sprawdzania"))
  self.set_new()
  self.assertIn("Nie mam sprawdzonego sposobu",self.send(NEW))
 def test_exact_learned_measurement_not_generic_health(self):
  from glb_preview_fixture060 import FILES as GOOD
  (self.root/"A.glb").write_bytes(GOOD["model.glb"]);(self.root/"B.glb").write_bytes(GOOD["model.glb"])
  (self.root/"New.png").write_bytes(base.FILES["Obraz.png"])
  self.assertIn("2/2 ma odczyt",self.send("Jakie wymiary mają Obraz.png i A.glb?"))
  self.assertIn("Zapamiętałem sprawdzony sposób",self.send(LEARN))
  self.assertEqual(json.loads(sh.load(self.state.chat))["rows"][0]["mode"],"dimensions")
  with patch.object(legacy.artifact.glb_summary053,"run",side_effect=AssertionError("generic metadata substituted")):
   a=self.send("Zrób tę samą kontrolę dla New.png i B.glb");self.assertIn("Proponuję",a);self.assertNotIn("metadane GLB",a)
   a=self.send("Wykonaj tę kontrolę");self.assertIn("2/2 ma odczyt",a);self.assertIn("wymiary lokalnych siatek",a);self.assertNotIn("metadane GLB",a)
 def test_exact_native_fixture_restart_and_checkpoint(self):
  from goal_workflow_shape_fixture068 import STEPS,FILES,MUTATION
  from goal_read_runner068 import ChatStore
  import goal_runner068 as lifecycle
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(str(root/"journal.sqlite"));state=gui.State(Workspace(root),m,base.NoModel());cp=learned=None
   try:
    for i,(q,e) in enumerate(STEPS):
     if i==2:
      m.db.close();m=Memory(str(root/"journal.sqlite"));state=gui.State(Workspace(root),m,base.NoModel())
     if i==5:(root/"Inne.json").write_bytes(MUTATION)
     a=state.action("chat_send",{"text":q})["answer"];self.assertIn(e,a,(i,a))
     r=sh.load(state.chat);cur=lifecycle.load(ChatStore(state.chat))
     if i==0:cp=cur;self.assertEqual(r,"")
     if i==1:learned=r
     if i in (1,2,3,4):self.assertEqual(cur,cp);self.assertEqual(r,learned)
     if i==5:cp=cur;self.assertIn("Powtórzone klucze w tych samych obiektach JSON: 3",a);self.assertNotIn("Dane.csv",a)
     if i==6:self.assertEqual(cur,cp);self.assertIn("z czasu wcześniejszego odczytu",a)
     if i==8:cp=cur;self.assertEqual(json.loads(r)["rows"][0]["mode"],"dimensions")
     if i==9:self.assertEqual(cp,cur);self.assertNotIn("metadane GLB",a)
     if i==10:self.assertNotIn("metadane GLB",a)
     if i>=11:self.assertEqual(json.loads(r)["rows"],[])
    self.assertEqual({n:(root/n).read_bytes() for n in FILES},{**FILES,"Inne.json":MUTATION})
   finally:m.db.close()
 def test_definition_drift_hold_before_any_read(self):
  from glb_preview_fixture060 import FILES as GOOD
  (self.root/"A.glb").write_bytes(GOOD["model.glb"]);(self.root/"B.glb").write_bytes(GOOD["model.glb"])
  (self.root/"New.png").write_bytes(base.FILES["Obraz.png"])
  self.send("Jakie wymiary mają Obraz.png i A.glb?");self.send(LEARN)
  raw=json.loads(sh.load(self.state.chat));row=raw["rows"][0]
  self.assertEqual(row["steps"],[[0,"png"],[1,"glb"]])
  row["steps"].append([1,"glbmeta"]);sh.save(self.state.chat,json.dumps(raw))
  with patch.object(legacy.artifact.glb_summary053,"run",side_effect=AssertionError("definition drift read")),patch.object(legacy.artifact.png_info052,"run",side_effect=AssertionError("definition drift read")):
   a=self.send("Sprawdź tak samo New.png i B.glb");self.assertIn("Nie mam sprawdzonego sposobu",a)
 def test_combined_metric_preference_and_workflow_shape(self):
  import goal_metric_preference068 as pref
  q="Sprawdź wielkość Miasto.glb i Miasto2.glb"
  self.assertIn("Który wynik",self.send(q))
  a=self.send("Nie, chodziło mi o rozmiar pliku, nie wymiary")
  self.assertIn("2/2 ma odczyt",a);self.assertIn("Zapamiętałem ten wybór",a)
  self.assertIn("Zapamiętałem sprawdzony sposób",self.send(LEARN))
  (self.root/"Wieza.glb").write_bytes(base.FILES["Miasto.glb"]);(self.root/"Most.glb").write_bytes(base.FILES["Miasto.glb"])
  self.assertIn("Proponuję sprawdzony wcześniej sposób",self.send("Sprawdź tak samo Wieza.glb i Most.glb"))
  self.assertIn("2/2 ma odczyt",self.send("Tak"))
  self.assertEqual(json.loads(pref.load(self.state.chat))["rows"][0]["mode"],"metadata")
  self.assertEqual(json.loads(sh.load(self.state.chat))["rows"][0]["mode"],"metadata")
  self.assertIn("Zapomniałem zapamiętane sposoby",self.send("Zapomnij sposób sprawdzania"))
  self.assertEqual(json.loads(sh.load(self.state.chat))["rows"],[])
  self.assertIn("Proponuję tę opcję",self.send(q))
  self.assertIn("Zapomniałem wybory pomiaru",self.send("Zapomnij wybór pomiaru"))
  self.assertEqual(json.loads(pref.load(self.state.chat))["rows"],[])
