import unittest,tempfile,base64
import gui,model_scene_budget064 as a
from agent import Workspace,Memory
from glb_tube064 import build,request
from model_scene_budget_fixture064 import Q,ONE,MANY,check
class NoModel:
 def complete(self,*args):raise AssertionError
class ModelBudget(unittest.TestCase):
 def test_parse(self):
  self.assertEqual(a.request(ONE),(1,0));self.assertEqual(a.request(MANY),(100,10000));self.assertIsNone(a.request("Czy ten model nadaje się do pieczenia?"))
 def test_actual(self):
  raw=build(request(Q))[0];check(raw,a.report(raw,100,10000));self.assertIn("zapas 800",a.report(raw,100,20000));self.assertIn("Bez budżetu",a.report(raw,1,0))
 def test_invalid(self):
  with self.assertRaises((ValueError,TypeError)):a.report(None,1,0)
 def test_chat(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    self.assertIn(a.BAD,s.action("chat_send",{"text":ONE})["answer"])
    r=s.action("chat_send",{"text":Q});archive=base64.b64decode(r["model_archive"]);check(archive,s.action("chat_send",{"text":MANY})["answer"])
    self.assertIn(a.BAD,s.action("chat_send",{"text":ONE})["answer"])
   finally:mem.db.close()
