import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,python_lexical063 as lexical
from python_lexical_fixture063 import FILES,Q
class NoModel:
 def complete(self,*a):raise AssertionError
class Lexical(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(lexical.scan('x = (1]')[0],"error")
  self.assertEqual(lexical.scan('x = r"\\\\" # )')[0],"ok")
  self.assertEqual(lexical.scan('x = f"{(1)}"')[0],"held")
  self.assertEqual(lexical.scan('x = (1 + \\\n 2)')[0],"ok")
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    for q,expected in Q:
     answer=s.action("chat_send",{"text":q})["answer"];self.assertIn(expected,answer);self.assertIn("nie pełny parser",answer)
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),v)
   finally:m.db.close()
