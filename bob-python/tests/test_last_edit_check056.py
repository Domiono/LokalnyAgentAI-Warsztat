import unittest,tempfile
from pathlib import Path
import gui,last_edit_check056 as l
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class LastEditCheck(unittest.TestCase):
 def test_actual_journal(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/'config.json';p.write_bytes(b'{"fps":60}\r\n');m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   def send(x):return s.action('chat_send',{'text':x})['answer']
   self.assertIn('Nie potwierdziłem',send('Czy ostatnia poprawka nadal jest w pliku?'))
   send('Ustaw klucz fps w pliku config.json na 30');self.assertEqual(len(s.w.pending),1);key=next(iter(s.w.pending));s.action('apply',{'id':key})
   self.assertIn('nadal ma dokładnie zapisane bajty',send('Sprawdź zapis ostatniej poprawki'))
   p.write_bytes(b'{"fps":31}\r\n');self.assertIn('Nie potwierdziłem',send('Sprawdź zapis ostatniej poprawki'));self.assertEqual(p.read_bytes(),b'{"fps":31}\r\n');m.db.close()
 def test_commands(self):
  self.assertTrue(l.requested('Zweryfikuj ostatni zapis poprawki'))
  self.assertFalse(l.requested('Cofnij ostatnią poprawkę'))
