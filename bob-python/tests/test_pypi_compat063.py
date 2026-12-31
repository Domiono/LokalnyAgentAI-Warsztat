import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,pypi_compat063 as m
from pypi_compat_fixture063 import Q,BAD,EXPECTED,read
class NoModel:
 def complete(self,*a):raise AssertionError
class Compat(unittest.TestCase):
 def test_policy(self):
  self.assertTrue(m.compatible("~=3.8,!=3.10.*","3.11"))
  self.assertFalse(m.compatible(">=3.12","3.11"))
  self.assertIsNone(m.compatible(">=3.11rc1","3.11"))
 def test_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);memory=Memory(d/'m.sqlite');s=gui.State(Workspace(d),memory,NoModel())
   try:
    with patch.object(m,"read",side_effect=read) as mock:
     a=s.action("chat_send",{"text":Q})["answer"]
     self.assertIn(EXPECTED,a);self.assertIn("1.0.0: zgodna deklaracja",a);self.assertIn("2.0.0: niezgodna deklaracja",a);self.assertIn("https://pypi.org/project/demolib/1.0.0/",a)
     self.assertIn("Nie potwierdziłem",s.action("chat_send",{"text":BAD})["answer"]);self.assertEqual(mock.call_count,2)
   finally:memory.db.close()
