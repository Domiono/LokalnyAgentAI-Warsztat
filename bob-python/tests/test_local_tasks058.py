import unittest,tempfile,json
from pathlib import Path
import gui,local_tasks058 as t,personal_memory
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class Tasks(unittest.TestCase):
 def test_policy(self):
  raw='{"next":1,"items":[]}'
  r,msg,changed=t.apply(raw,t.request('Dodaj zadanie do listy: sprawdź projekt'));self.assertTrue(changed);self.assertEqual(json.loads(r)['items'][0]['title'],'sprawdź projekt')
  self.assertFalse(t.apply(r,t.request('Dodaj zadanie do listy: Sprawdź projekt'))[2])
  done,_,_=t.apply(r,t.request('Oznacz zadanie 1 jako wykonane'));self.assertTrue(json.loads(done)['items'][0]['done'])
  opened,_,_=t.apply(done,t.request('Otwórz ponownie zadanie z listy 1'));self.assertFalse(json.loads(opened)['items'][0]['done'])
  removed,_,_=t.apply(opened,t.request('Usuń zadanie z listy 1'));self.assertEqual(json.loads(removed),{'next':2,'items':[]})
  self.assertTrue(t.bad_title('PESEL 12345678901'));self.assertIsNotNone(t.request('Dodaj zadanie do listy:'));self.assertIsNone(t.request('Dodaj zadanie do gry'))
  self.assertEqual(personal_memory.model_history([{'role':'user','content':'Dodaj zadanie do listy: ABC'},{'role':'assistant','content':'ABC'},{'role':'user','content':'hej'}]),[{'role':'user','content':'hej'}])
 def test_persistence(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);db=root/'test.sqlite'
   m=Memory(db);s=gui.State(Workspace(root),m,NoModel())
   self.assertIn('zadanie 1',s.action('chat_send',{'text':'Dodaj zadanie do listy: Zorza QA'})['answer'])
   self.assertIn('zadanie 2',s.action('chat_send',{'text':'Dodaj zadanie do listy: Test QA'})['answer'])
   self.assertIn('wykonane',s.action('chat_send',{'text':'Oznacz zadanie 1 jako wykonane'})['answer']);m.db.close()
   m=Memory(db);s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Pokaż listę zadań'})['answer'];self.assertIn('1. [wykonane] Zorza QA',r);self.assertIn('2. [otwarte] Test QA',r)
   self.assertIn('Usunąłem zadanie 2',s.action('chat_send',{'text':'Usuń zadanie z listy 2'})['answer'])
   self.assertNotIn('Test QA',s.action('chat_send',{'text':'Pokaż listę zadań'})['answer'])
   self.assertIn('zadanie 3',s.action('chat_send',{'text':'Dodaj zadanie do listy: Trzeci test'})['answer']);m.db.close()
