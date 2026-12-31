import unittest,tempfile,base64,copy
from pathlib import Path
from creative_recipe import CreativeJobs
from agent import Workspace,Memory
import gui,absolute_model064 as a,sketch_stack_height066 as s
from sketch_stack_height_fixture066 import Q,EDIT,BAD,EXPECTED,verify,unchanged
class NoModel:
 def complete(self,*args):raise AssertionError("Unexpected inference")
class TestStack(unittest.TestCase):
 def test_geometry_and_held(self):
  before,_,old,_=a.build(a.request(Q));verify(old,False);after,n=s.resized(before,"kolumna",.55);self.assertEqual(n,2);_,_,new,_=a.pack(after);unchanged(verify(old,False),verify(new))
  self.assertIn("przesunięto 2",s.difference(before,after))
  for part,h in (("kolumna",4),("boczny",.2),("brak",.5)):
   with self.assertRaises(ValueError):s.resized(before,part,h)
  bad=copy.deepcopy(before);bad["parts"][2]["position"][0]=.08
  with self.assertRaises(ValueError):s.resized(bad,"kolumna",.55)
 def test_actual_chat_and_undo(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel());state.creative=CreativeJobs(Path(d)/"creative")
   try:
    old=state.action("chat_send",{"text":Q});before=verify(base64.b64decode(old["model_archive"]),False)
    new=state.action("chat_send",{"text":EDIT});self.assertIn(EXPECTED,new["answer"]);after=verify(base64.b64decode(new["model_archive"]));unchanged(before,after)
    bad=state.action("chat_send",{"text":BAD});self.assertIn("Nie zmieniłem wysokości stosu",bad["answer"]);self.assertNotIn("model_archive",bad)
    diff=state.action("chat_send",{"text":"Co sie zmienilo w szkicu 3D"});self.assertIn("przesunięto 2",diff["answer"])
    undo=state.action("chat_send",{"text":"Cofnij zmiane szkicu 3D"});self.assertIn("Cofnąłem zmianę",undo["answer"])
    redone=state.action("chat_send",{"text":"Ponow zmiane szkicu 3D"});self.assertIn("Ponowiłem zmianę",redone["answer"])
    self.assertEqual(len(list((Path(d)/"creative").glob("*/recipe.json"))),2)
   finally:mem.db.close()
