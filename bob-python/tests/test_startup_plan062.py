import unittest,tempfile,json
from pathlib import Path
from agent import Workspace,Memory
import gui,startup_plan062 as plan,project_tasks062 as tasks
from godot_startup_fixture062 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Plan(unittest.TestCase):
 def test_atomic(self):
  key="a"*64;raw="{}"
  for i in range(19):raw,_=tasks.apply(raw,key,"add","zadanie "+str(i))
  detail={"missing":[("a.tres",False),("b.gd",True)],"partial":False}
  self.assertEqual(plan.prepare(raw,key,detail),(None,plan.HOLD))
  raw,result=plan.prepare("{}",key,detail);self.assertIn("dodane zadania 2",result)
  self.assertIn("Sprawdź UID",raw)
  raw,_=tasks.apply(raw,key,"done",1)
  self.assertIn("już na liście 2",plan.prepare(raw,key,detail)[1])
  self.assertIsNone(plan.prepare(raw,key,detail)[0])
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    for q,part in (("Zaplanuj naprawę startu Godot","dodane zadania 2"),("Pokaż zadania projektu","missing_base.gd"),("Zapisz plan naprawy startu Godot","już na liście 2")):
     ans=s.action('chat_send',{'text':q})['answer'];self.assertIn(part,ans);self.assertNotIn("unused_missing",ans)
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),v)
   finally:m.db.close()
