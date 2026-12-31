import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
import workshop_route066 as r
class Workshop(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup)
  h=patch.object(Path,"home",return_value=Path(td.name));h.start();self.addCleanup(h.stop)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(self.w,self.db,object())
 def test_actual_offline_workshop_route_uses_exact_review(self):
  expected=(("Pokaz plik probe.py","analysis","chat"),("Napraw bledy z zapisanych testow projektu","programming","chat"),
    ("Stworz teksture PBR kamienia","material","material"),("Stworz teksture PBR kamienia lokalnie","material","chat"),
    ("Stworz model 3D lawki","model3d","model3d"),("Wygeneruj ilustracje ogrodu","image","chat"),
    ("Sprawdz w internecie, czy SQLite obsluguje format JSON","research","chat"),("Jak masz na imie?","chat","chat"))
  with patch.object(self.w,"path",side_effect=AssertionError("unexpected project read")),patch.object(r.task_router,"route",side_effect=AssertionError("unexpected model")):
   for q,tool,dest in expected:
    out=self.s.action("route_task",{"task":q});self.assertEqual(out["tool"],tool);self.assertEqual(out["destination"],dest)
    self.assertEqual(out["evidence"],"verified_parser");self.assertEqual(out["prompt"],q)
  self.assertFalse(self.w.pending);self.assertFalse(self.s.chat.history())
 def test_unclear_sensitive_mixed_no_model(self):
  class Ready:
   def is_ready(self):raise AssertionError("should hold before model")
  for q in ("Jaki rozmiar ma model.glb?","Pokaż plik probe.py i usuń settings.json","token=synthetic-secret"):
   out=r.recommend(Ready(),q);self.assertEqual(out["destination"],"none")
  self.assertEqual(self.s.action("route_task",{"task":"Zrob z tym porzadek"})["destination"],"none")
 def test_model_only_not_verified_and_chat_only(self):
  class Ready:
   def is_ready(self):return True
  with patch.object(r.task_router,"route",return_value={"tool":"programming"}),patch("model_profiles.preview_mode",return_value=False):
   result=r.recommend(Ready(),"Rozwiąż tę trudną sprawę");self.assertEqual(result["evidence"],"model_unverified")
   self.assertEqual(result["destination"],"chat");self.assertEqual(result["tool"],"programming")
 def test_no_model_start_in_preview(self):
  class Ready:
   def is_ready(self):return True
  with patch.object(r.task_router,"route",side_effect=AssertionError),patch("model_profiles.preview_mode",return_value=True):
   self.assertEqual(r.recommend(Ready(),"Zrób z tym porządek")["destination"],"none")
 def test_existing_route_protocol_not_changed(self):
  self.assertEqual(r.task_router.validate({"tool":"analysis"},"x")["tool"],"analysis")
