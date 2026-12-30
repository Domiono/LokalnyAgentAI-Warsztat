import unittest,tempfile,json
from pathlib import Path
from agent import Workspace,Memory
from gui import State
import personal_memory as t
class Capture:
 def __init__(self):self.calls=[]
 def complete(self,messages,tools):
  self.calls.append(messages);return {'content':json.dumps({'name':'final','arguments':{'text':'Test'}})}
class Recall(unittest.TestCase):
 def test_rank(self):
  notes=['inne dane '+str(i) for i in range(12)]+['Projekt Zorza ma kolor turkusowy.']
  self.assertNotIn('turkusowy',t.context(notes))
  result=t.context(notes,query='Jaki kolor ma projekt Zorza?')
  self.assertIn('turkusowy',result);self.assertLess(len(result),1450)
  self.assertIn('1 pasujących informacji',t.search(notes,'Zorza kolor'))
  self.assertIn('Nie znalazłem',t.search(notes,'Zorza czerwony'))
  self.assertTrue(t.command_sensitive(t.command('Znajdź w pamięci hasło')))
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);model=Capture();m=Memory(':memory:');s=State(Workspace(root),m,model)
   s.chat.send('Zapamiętaj, że Projekt Zorza ma kolor turkusowy.')
   for i in range(10):s.chat.send('Zapamiętaj, że inne dane '+str(i))
   r=s.chat.send('Znajdź w pamięci Zorza');self.assertIn('turkusowy',r['answer']);self.assertEqual(model.calls,[])
   s.chat.send('Jaki kolor ma projekt Zorza?');self.assertIn('turkusowy',model.calls[-1][0]['content'])
   s.chat.send('Zapomnij, że Projekt Zorza ma kolor turkusowy.')
   self.assertIn('Nie znalazłem',s.chat.send('Znajdź w pamięci Zorza')['answer']);m.db.close()
