import os,tempfile,unittest,base64
from pathlib import Path
from unittest.mock import patch,MagicMock
from agent import Workspace,Memory
from creative_recipe import CreativeJobs
import gui,model_material067 as m
from model_material_fixture067 import BASE,Q,Q2,ASCII,ASCII2,TABLE,TABLE2,BAD,EDIT_METAL,EDIT_WOOD,STALE,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class Material(unittest.TestCase):
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel());s.creative=CreativeJobs(Path(d)/"creative");s.repo=MagicMock()
   try:
    with patch.object(s.chat,"stage",side_effect=AssertionError("remote not requested")),patch.object(s.chat,"ensure_remote_available",side_effect=AssertionError("remote not needed")):
     base=base64.b64decode(s.action("chat_send",{"text":BASE})["model_archive"])
     for q in (Q,Q2):
      res=s.action("chat_send",{"text":q});self.assertIn("drewno we wszystkich 8 częściach",res["answer"]);self.assertIn("Zachowałem dokładne wymiary",res["answer"]);new=base64.b64decode(res["model_archive"]);verify(new,"chair",base);base=new
     res=s.action("chat_send",{"text":EDIT_METAL});mid=base64.b64decode(res["model_archive"]);verify(mid,"chair_metal",base)
     res=s.action("chat_send",{"text":EDIT_WOOD});new=base64.b64decode(res["model_archive"]);verify(new,"chair",mid)
     s.action("chat_send",{"text":"Ile to 2+2?"})
     for stale in (STALE,"Zmien krzeslo na drewniane"):
      res=s.action("chat_send",{"text":stale});self.assertIn(m.HOLD,res["answer"]);self.assertNotIn("model_archive",res)
     res=s.action("chat_send",{"text":TABLE});self.assertIn("Materiał główny: metal",res["answer"]);new=base64.b64decode(res["model_archive"]);verify(new,"table_metal")
     res=s.action("chat_send",{"text":TABLE2});self.assertIn("Materiał główny: drewno",res["answer"]);verify(base64.b64decode(res["model_archive"]),"table_wood",new)
     res=s.action("chat_send",{"text":BAD});self.assertIn("Nie zmieniłem materiału modelu",res["answer"]);self.assertNotIn("model_archive",res)
   finally:mem.db.close()
 def test_legacy_resize_and_color_after_whole_or_mixed(self):
  import sketch_edit059 as e
  for q in (Q,TABLE2):
   c=m.request(q);source=m.tp.parse("zrob model 3d "+c["noun"]);r,_=m.convert(source,c)
   after,_=e.revise(r,e.request("Zmien szerokosc szkicu 3D na 105 cm"))
   self.assertEqual(e.specification(after)["width"],1.05);self.assertEqual(after["materials"],r["materials"])
   changed,_=e.revise(after,e.request("Zmien kolor szkicu 3D na czerwony"))
   self.assertEqual(changed["parts"],after["parts"]);self.assertEqual(changed["materials"][0]["color"],[.55,.055,.04]);self.assertEqual(changed["materials"][1:],after["materials"][1:])
 def test_do_not_intercept_compositions(self):
  from natural_composition_fixture066 import Q,Q2,BAD,AMBIG
  for text in (Q,Q2,BAD,AMBIG):
   self.assertIsNone(m.request(text))
  self.assertIsNotNone(m.request("zrób całe drewniane krzesło"))
  self.assertIsNotNone(m.request("Zmień je na całe z drewna, bez zmiany wymiarów."))
 def test_all_presets_and_pronoun(self):
  for noun in ("lawki","stolka","stolu","skrzyni","donicy","slupka","latarni","ogrodzenia","szafki","krzesla"):
   c=m.request("Zrob cale drewniane "+noun);source=m.tp.parse("zrob model 3d "+noun);r,n=m.convert(source,c)
   self.assertEqual(len(r["materials"]),1);self.assertEqual(r["materials"][0]["texture"],"wood")
  self.assertIsNone(m.request("Zrob zdjecie drewnianego krzesla"))
  self.assertFalse(m.request("Zrob drewniane krzeslo i metalowy stol"))
  self.assertIsNone(m.request("Nie zrob drewnianego krzesla"))
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel());s.creative=CreativeJobs(Path(d)/"creative")
   try:
    res=s.action("chat_send",{"text":"Zrob je cale drewniane"});self.assertIn("Nie potwierdziłem aktualnego modelu",res["answer"]);self.assertNotIn("model_archive",res)
    res=s.action("chat_send",{"text":Q2});verify(base64.b64decode(res["model_archive"]),"chair_default")
   finally:mem.db.close()
