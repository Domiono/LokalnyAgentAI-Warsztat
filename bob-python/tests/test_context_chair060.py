import unittest,tempfile
from unittest.mock import patch
from agent import Workspace,Memory
import gui,public_web,web_search,template_preset,sketch_edit059,dialogue059
from sketch_renderer059 import render
OLD="W tym profilu przygotowuję proste modele 3D z gotowych szablonów: ławkę, stołek, stół, skrzynię, donicę, słupek, latarnię, ogrodzenie i szafkę. Złożony lub niestandardowy model wymaga dalszego dopracowania."
class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected local inference")
class TestContextChair(unittest.TestCase):
 def test_context_after_legacy_message(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch("chat_agent.preview_mode",return_value=True),patch.object(web_search,"search",side_effect=AssertionError("unexpected network")),patch.object(public_web,"read_url",side_effect=AssertionError("unexpected fetch")):
    a=state.action("chat_send",{"text":"możesz wygenerować model 3d samochodu?"})["history"][-1]
    answer=a.get("content",a.get("text",""));self.assertIn("dalszego dopracowania",answer)
    a=state.action("chat_send",{"text":'co to znaczy "dalszego dopracowania" ?'})["history"][-1]
    self.assertIn("dodatkowego modelowania",a.get("content",a.get("text","")))
   mem.db.close()
  self.assertIsNotNone(dialogue059.clarify_template('co to znaczy "dalszego dopracowania" ?',OLD))
  self.assertFalse(dialogue059.clarification('co to znaczy "nieznany termin"?',OLD))
 def test_chair_geometry_and_preview(self):
  q="możesz wygenerować model 3d krzesła?"
  r=template_preset.parse(q)
  self.assertEqual(r["name"],"chair")
  spec=sketch_edit059.specification(r)
  self.assertEqual([spec[x] for x in ("width","depth","height")],[.46,.52,.85])
  self.assertEqual(len([p for p in r["parts"] if "front_leg" in p["name"]or"rear_upright" in p["name"]]),4)
  self.assertTrue(any(p["name"]=="backrest" for p in r["parts"]))
  for view in ("studio","front","right"):
   self.assertTrue(render(r,view).startswith(b"\x89PNG"))
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   from creative_recipe import CreativeJobs
   from pathlib import Path
   state.creative=CreativeJobs(Path(d)/"creative")
   a=state.action("chat_send",{"text":q})
   self.assertIn("Krzesło 3D z oparciem",a["answer"])
   mem.db.close()
