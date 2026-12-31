import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,python_dependency_research063 as m
from python_dependency_research_fixture063 import FILES,Q,EXPECTED,read
class NoModel:
 def complete(self,*a):raise AssertionError
class Research(unittest.TestCase):
 def test_policy(self):
  with patch.object(m.pypi,"run",side_effect=read) as mock:
   summary,results=m.lookup(["PIL","yaml","internal_widget"])
   self.assertEqual(summary,EXPECTED);self.assertEqual([x.args[0] for x in mock.call_args_list],["Pillow","PyYAML"])
  with patch.object(m.pypi,"run",side_effect=OSError()) as mock:
   summary,res=m.lookup(["PIL","private_secret"]);self.assertIn("0/1",summary);self.assertFalse(res["links"]);self.assertEqual(mock.call_count,1)
  with patch.object(m.pypi,"run",side_effect=AssertionError):
   self.assertIn("pominięte 1",m.lookup(["unmapped_module"])[0])
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   memory=Memory(d/'m.sqlite');s=gui.State(Workspace(d),memory,NoModel())
   try:
    with patch.object(m.pypi,"run",side_effect=read) as mock:
     result=s.action("chat_send",{"text":Q})["answer"]
     self.assertIn(EXPECTED,result);self.assertIn("https://pypi.org/project/pillow/",result);self.assertIn("https://pypi.org/project/pyyaml/",result)
     self.assertNotIn("internal_widget",result);self.assertEqual([x.args[0] for x in mock.call_args_list],["Pillow","PyYAML"])
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),v)
   finally:memory.db.close()
