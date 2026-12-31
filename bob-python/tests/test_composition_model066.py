import unittest,tempfile,base64
from pathlib import Path
from creative_recipe import CreativeJobs
from agent import Workspace,Memory
import gui,composition_model066 as composition
from composition_model_fixture066 import Q,ROW,RING,BAD,verify
class NoModel:
 def complete(self,*args):raise AssertionError("Unexpected inference")
class TestComposition(unittest.TestCase):
 def test_varied_geometry(self):
  for q in (Q,ROW,RING):
   with self.subTest(q=q):
    r,png,archive,report=composition.build(composition.request(q));self.assertEqual(verify(archive,q),r)
 def test_invalid_spacing_and_support(self):
  for q in (BAD,Q.split(";")[0]+"; czerwony walec kubek 10x10x15 cm na srodku blat",Q.replace("odsun 3","odsun 28"),ROW.replace("odstep 20","odstep 6"),RING.replace("promien 20","promien 2"),RING.replace("promien 20","promien 35"),ROW.replace("na czesci baza","na czesci brak")):
   with self.subTest(q=q):
    with self.assertRaises((ValueError,TypeError)):composition.build(composition.request(q))
 def test_actual_dispatch_and_preview(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel());s.creative=CreativeJobs(Path(d)/"creative")
   try:
    for q in (Q,ROW,RING):
     res=s.action("chat_send",{"text":q});self.assertIn("Utworzyłem własny model z układu",res["answer"]);verify(base64.b64decode(res["model_archive"]),q)
    res=s.action("chat_send",{"text":BAD});self.assertIn("Nie utworzyłem modelu z układu",res["answer"]);self.assertNotIn("model_archive",res)
    self.assertEqual(len(list((Path(d)/"creative").glob("*/recipe.json"))),3)
    res=s.action("chat_send",{"text":"Pokaz szkic 3D z przodu"});self.assertIn("Szkic 3D z przodu",res["answer"]);self.assertTrue(res["history"][-1].get("media_id"))
   finally:mem.db.close()
