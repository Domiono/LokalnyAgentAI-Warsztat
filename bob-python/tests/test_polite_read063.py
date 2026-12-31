import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,polite_read063 as p
from polite_read_fixture063 import FILES,Q
class NoModel:
 def complete(self,*a):raise AssertionError
class Polite(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(p.canonical("Bob, czy mógłbyś mi porównać awarie w logach Old.log i New.log?"),"porównaj awarie w logach Old.log i New.log?")
  self.assertEqual(p.canonical("Czy możesz sprawdzić czego brakuje do uruchomienia Entry.py?"),"sprawdź czego brakuje do uruchomienia Entry.py?")
  for t in ("Nie sprawdzaj projektu","Czy możesz usunąć plik?","Czy możesz sprawdzić\nprojekt?","Czy możesz napisać bajkę?"):
   self.assertEqual(p.canonical(t),t)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    for question,expected in Q:
     self.assertIn(expected,s.action("chat_send",{"text":question})["answer"])
     self.assertEqual(s.chat.history()[-2]["content"],question)
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),v)
   finally:m.db.close()
