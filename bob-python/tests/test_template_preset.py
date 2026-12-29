import unittest,os,tempfile
from unittest.mock import patch
from template_preset import parse
class TestTemplatePreset(unittest.TestCase):
 def test_supported_defaults(self):
  for noun,kind in [('ławki','bench'),('stołka','stool'),('stołu','table'),('skrzyni','crate'),('donicy','planter'),('słupka','bollard'),('latarni','streetlamp'),('ogrodzenia','fence'),('szafki','cabinet')]:
   recipe=parse('Zrób mi model 3D '+noun)
   self.assertEqual(recipe['name'],kind,noun)
   self.assertGreater(len(recipe['parts']),0)
 def test_material_color_and_refusal(self):
  r=parse('Wygeneruj model 3D czerwonej metalowej ławki')
  self.assertEqual(r['materials'][0]['texture'],'metal')
  self.assertEqual(r['materials'][0]['color'],[.55,.055,.04])
  for q in ['Zrób model 3D ławki i stołu','Zrób model 3D ławki szerokiej na 2 m','Zrób model 3D ławki bez oparcia','Czy masz model 3D ławki?','Zrób model 3D człowieka','Zrób model 3D ławki z poufnymi danymi']:
   self.assertIsNone(parse(q),q)
 def test_conversation_profile_without_model_or_github(self):
  from agent import Memory,Workspace
  import gui
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:")
   try:
    s=gui.State(Workspace(d),mem,gui.PhotoOnlyModel())
    s.creative.root=__import__("pathlib").Path(d)/"creative"
    with patch.dict(os.environ,{"LOCAL_AGENT_MODEL_MODE":"bielik_chat_preview"}),patch("agent.urllib.request.urlopen") as http:
     result=s.chat.send("Zrób mi model 3D drewnianej ławki")
     self.assertIn("standardowych wymiarach",result["answer"])
     self.assertEqual(result["recipe"]["name"],"bench")
     self.assertEqual(len(list(s.creative.root.glob("*/recipe.json"))),1)
     http.assert_not_called()
   finally:mem.db.close()
