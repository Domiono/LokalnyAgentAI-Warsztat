import unittest,tempfile
from pathlib import Path
import calendar058 as c,gui
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError('no model')
class Calendar(unittest.TestCase):
 def test_calendar(self):
  cases=[('Ile dni od 28.02.2024 do 01.03.2024?','2 dni'),('Ile dni między 2024-03-01 a 2024-02-28?','-2 dni'),('Jaki dzień tygodnia 2026-12-30?','środa'),('Jaka data 1 dzień po 2024-02-28?','2024-02-29 (czwartek)'),('Jaka data 1 dzień przed 2025-01-01?','2024-12-31 (wtorek)'),('Ile dni od 2025-02-29 do 2025-03-01?','Nieprawidłowa'),('Jaka data 1 dzień po 9999-12-31?','poza zakresem')]
  for req,want in cases:self.assertIn(want,c.run(req),req)
  self.assertIsNone(c.run('Popraw kod obliczania dni'));self.assertIsNone(c.run('jaka data za pięć dni?'))
 def test_chat_no_model(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);m=Memory(root/'test.sqlite');s=gui.State(Workspace(root),m,NoModel())
   self.assertIn('2024-02-29',s.action('chat_send',{'text':'Jaka data 1 dzień po 2024-02-28?'})['answer']);m.db.close()
