import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui
from project_tasks062 import apply,request
class NoModel:
 def complete(self,*a):raise AssertionError
class Tasks(unittest.TestCase):
 def test_scope_and_mutation(self):
  a="a"*64;b="b"*64
  raw,msg=apply("{}",a,"add","Popraw model drzewa");self.assertIn("nr 1",msg)
  self.assertIsNone(apply(raw,a,"add","Popraw model drzewa")[0])
  self.assertNotIn("drzewa",apply(raw,b,"list",None)[1])
  raw,msg=apply(raw,a,"done",1);self.assertIn("1 zakończone",apply(raw,a,"list",None)[1])
  raw,msg=apply(raw,a,"reopen",1);self.assertIn("1 otwarte",apply(raw,a,"list",None)[1])
  raw,msg=apply(raw,a,"drop",1);self.assertNotIn("drzewa",apply(raw,a,"list",None)[1])
  self.assertIsNone(apply(raw,a,"add","token: abc")[0]);self.assertIsNone(apply("bad",a,"add","test")[0])
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    for q,part in (("Dodaj zadanie do projektu: Popraw model drzewa","nr 1"),("Pokaż zadania projektu","Popraw model drzewa"),("Oznacz zadanie projektu 1 jako zrobione","zrobione"),("Co zostało do zrobienia w projekcie?","1 zakończone")):
     self.assertIn(part,s.action('chat_send',{'text':q})['answer'])
   finally:m.db.close()
