import os,tempfile,unittest,base64
from pathlib import Path
from unittest.mock import patch,MagicMock
from agent import Workspace,Memory
from creative_recipe import CreativeJobs
import gui,preset_local066 as p
from preset_local_fixture066 import Q,ASCII,verify
class NoModel:
 def complete(self,*arg):raise AssertionError("Unexpected local inference")
class TestLocalPreset(unittest.TestCase):
 def test_chair_plain_with_or_without_repository(self):
  for connected in (False,True):
   with self.subTest(connected=connected),tempfile.TemporaryDirectory() as d:
    mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel());s.creative=CreativeJobs(Path(d)/"creative")
    if connected:s.repo=MagicMock()
    try:
     with patch("chat_agent.preview_mode",return_value=True),patch.object(s.chat,"ensure_remote_available",side_effect=AssertionError("unexpected remote check")),patch.object(s.chat,"stage",side_effect=AssertionError("unexpected remote stage")),patch("agent.urllib.request.urlopen",side_effect=AssertionError("unexpected network")) as http:
      res=s.action("chat_send",{"text":Q if connected else ASCII});self.assertIn("Utworzyłem rzeczywisty GLB lokalnie",res["answer"]);verify(base64.b64decode(res["model_archive"]))
      self.assertEqual(res["recipe"]["name"],"chair");self.assertEqual(s.chat.last_anchor()["kind"],"local_blender");http.assert_not_called()
      self.assertFalse(any(Path(d).glob("*.glb")))
    finally:mem.db.close()
 def test_all_presets_local(self):
  from template_preset import parse
  for noun in ("ławki","stołka","stołu","skrzyni","donicy","słupka","latarni","ogrodzenia","szafki","krzesła"):
   with self.subTest(noun=noun):
    recipe=parse("Zrób model 3D "+noun);r,png,a,report=p.pack(recipe);self.assertGreater(report["triangles"],0);self.assertGreater(len(a),1000)
 def test_explicit_render_remains_opt_in(self):
  self.assertFalse(p.explicit_render(Q));self.assertFalse(p.explicit_render("Zrób model 3D krzesła do Blendera"))
  self.assertTrue(p.explicit_render("Zrób studyjny render krzesła w Blenderze"))
  self.assertTrue(p.explicit_render("Zrób lokalnie realistyczny render krzesła w Blenderze"))
