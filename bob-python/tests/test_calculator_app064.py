import tempfile,unittest
from pathlib import Path
import calculator_app064 as a
from calculator_app_fixture064 import Q,BAD,EXPECTED,FORMULA,check
import gui
from agent import Workspace,Memory
class NoModel:
 def complete(self,*arg):raise AssertionError
class Calculator(unittest.TestCase):
 def test_browser_script(self):self.assertIn("PASS executable",check(a.build(FORMULA)[0]))
 def test_custom_expression(self):
  names,ops=a.parse("cena razy (100 minus rabat) przez 100")
  self.assertEqual(names,["cena","rabat"]);self.assertEqual(ops,[["v",0],["n",100.],["v",1],["o","-"],["o","*"],["n",100.],["o","/"]])
 def test_hold(self):
  for f in ("cena razy alert(1)","cena plus","cena razy (liczba","x;fetch(1)","cena liczba"):
   self.assertRaises(ValueError,a.parse,f)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);m=Memory(":memory:");s=gui.State(Workspace(d),m,NoModel())
   try:
    self.assertIn(EXPECTED,s.action("chat_send",{"text":Q})["answer"])
    raw=(d/"kalkulator.html").read_bytes();check(raw)
    self.assertIn("Nie nadpisałem",s.action("chat_send",{"text":Q})["answer"]);self.assertEqual((d/"kalkulator.html").read_bytes(),raw)
    self.assertIn(a.BAD,s.action("chat_send",{"text":BAD})["answer"]);self.assertFalse((d/"zly.html").exists())
   finally:m.db.close()
