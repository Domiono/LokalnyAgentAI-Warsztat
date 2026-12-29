import unittest,tempfile
from unittest.mock import patch
from agent import Workspace,Memory
import gui
from local_history052 import request,result,MARKER
class Model:
 def complete(self,messages,tools):raise AssertionError("no model")
class History052Tests(unittest.TestCase):
 def test_scope_and_repeat(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,Model())
   s.chat.add("user","Starszy tekst Łódź")
   s.chat.add("user","Zresetowano");s.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)");s.chat.db.commit()
   s.chat.add("assistant","Nowszy tekst Łódź")
   for _ in range(2):
    x=s.action("chat_send",{"text":"Znajdź w rozmowie Łódź"})["answer"]
    self.assertIn("Nowszy tekst Łódź",x);self.assertNotIn("Starszy tekst",x);self.assertEqual(x.count("Nowszy tekst"),1)
   history=s.chat.history(context_only=True);self.assertIn(MARKER,history[-1]["content"]);mem.db.close()
 def test_no_match(self):
  self.assertIsNone(request("Znajdź w internecie łódź"))
  self.assertIn("Nie znalazłem",result([("user","Znajdź w rozmowie abc",False,None)],"abc"))
