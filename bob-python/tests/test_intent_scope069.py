import tempfile,json,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,intent_scope069 as s,intent_corrections066 as lessons
from test_goal_flow068 import NoModel
from intent_scope_fixture069 import *
class Scope(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.db=Memory(':memory:');self.state=gui.State(Workspace(self.root),self.db,NoModel())
 def tearDown(self):self.db.db.close();self.t.cleanup()
 def send(self,q):
  with patch('research.run',side_effect=AssertionError('unexpected network')):return self.state.action('chat_send',{'text':q})['answer']
 def teach(self):
  for target,alias in (CSV_TEACH,JSON_TEACH):self.send(target);self.assertIn('Zapamiętałem skrót',self.send(alias))
  return lessons.stored(self.state.chat)
 def test_actual_scope_selection_and_no_read_before_choice(self):
  old=self.teach()
  for q in (CSV_Q,'Czy mógłbyś pokazać obroty kwartału dla innego pliku z tego projektu?','Proszę pokaż obroty kwartału w innym pliku'):
   with patch('intent_scope069.baseline.observe',side_effect=AssertionError('preview content')):
    a=self.send(q);self.assertIn('Znalazłem inne pliki tego samego typu (2)',a);self.assertNotIn('Prywatne',a);self.assertNotIn('Dane.csv',a);self.assertIn('Wybierz dokładnie jeden numer',self.send('Tak, odczytaj'))
   with patch('intent_scope069.baseline.observe',wraps=s.baseline.observe) as o:
    a=self.send('Odczytaj plik 2');self.assertIn('Suma: 44',a);self.assertEqual(o.call_count,1);self.assertEqual(o.call_args.args[1][0][1][0],'Trzecie.csv')
  for q in (JSON_Q,'Chciałabym zobaczyć porządek konfiguracji w innym pliku tego projektu','Odczytaj porządek konfiguracji dla nowego pliku'):
   with patch('intent_scope069.baseline.observe',side_effect=AssertionError('preview content')):
    a=self.send(q);self.assertIn('Znalazłem jeden inny plik',a);self.assertIn('Inne.json',a);self.assertNotIn('Config.json',a)
   self.assertIn('Powtórzone klucze w tych samych obiektach JSON: 2',self.send('Tak, odczytaj'))
  self.assertEqual(lessons.stored(self.state.chat),old);self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
 def test_changed_inventory_and_capacity_and_deleted_source(self):
  old=self.teach();self.assertIn('Znalazłem inne',self.send(CSV_Q));(self.root/'A.csv').write_bytes(b'x')
  with patch('intent_scope069.baseline.observe',side_effect=AssertionError('changed scope content')):
   self.assertEqual(self.send('Odczytaj plik 2'),s.STALE)
   for i in range(8):(self.root/f'N{i}.csv').write_bytes(b'x')
   self.assertEqual(self.send(CSV_Q),s.HOLD)
  for i in range(8):(self.root/f'N{i}.csv').unlink()
  (self.root/'Dane.csv').unlink();self.assertEqual(self.send(CSV_Q),s.HOLD);self.assertEqual(lessons.stored(self.state.chat),old)
 def test_unsafe_grammar_and_incomplete_inventory(self):
  self.teach()
  for q in [CSV_Q+' i wyślij dane','Nie '+CSV_Q,'Pokaz obroty kwartalu bez danych w innym pliku tego projektu','Pokaz obroty kwartalu w obcym projekcie','Czy warto pokazac obroty kwartalu w innym pliku']:
   self.assertIsNone(s.parse(q))
  with patch('intent_scope069.inventory',return_value=None),patch('intent_scope069.baseline.observe',side_effect=AssertionError('incomplete inventory content')):
   self.assertEqual(self.send(CSV_Q),s.HOLD)
 def test_new_path_incompatible_schema_and_cancel(self):
  self.teach();self.assertIn('Znalazłem inne',self.send(CSV_Q));(self.root/'Nowe.csv').write_bytes(b'Nazwa;Inna\nA;8\n')
  self.assertIn('Nie potwierdziłem bieżącego odczytu',self.send('Odczytaj plik 1'));self.assertIn('Znalazłem inne',self.send(CSV_Q))
  with patch('intent_scope069.baseline.observe',side_effect=AssertionError('cancel content')):self.assertIn('Anulowałem',self.send('Nie'))
 def test_locked_new_domains(self):
  from glb_preview_fixture060 import FILES as GOOD
  (self.root/'ModelA.glb').write_bytes(GOOD['model.glb']);(self.root/'ModelB.glb').write_bytes(GOOD['model.glb'])
  (self.root/'Stare.zip').write_bytes(b'old synthetic');(self.root/'A.zip').write_bytes(b'new a');(self.root/'B.zip').write_bytes(b'new b')
  data=json.loads((Path(__file__).resolve().parents[1]/'intent_scope_holdout069.json').read_text());seen=set()
  for target,alias,q,user,expected in data:
   if alias not in seen:self.send(target);self.assertIn('Zapamiętałem skrót',self.send('Zapamiętaj ten odczyt jako: '+alias));seen.add(alias)
   with patch('intent_scope069.baseline.observe',side_effect=AssertionError('preview content')):
    ans=self.send(q);self.assertIn('Nie odczytałem jeszcze treści',ans)
   self.assertIn(expected,self.send(user))
