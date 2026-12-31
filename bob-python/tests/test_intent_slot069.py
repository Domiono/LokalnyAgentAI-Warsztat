import tempfile,unittest,json
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,intent_slot069 as s,intent_corrections066 as lessons,intent_health067 as health
from test_goal_flow068 import NoModel
from intent_slot_fixture069 import *
class Slot(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.db=Memory(':memory:');self.state=gui.State(Workspace(self.root),self.db,NoModel())
 def tearDown(self):self.db.db.close();self.t.cleanup()
 def send(self,q):
  with patch('research.run',side_effect=AssertionError('unexpected network')):return self.state.action('chat_send',{'text':q})['answer']
 def teach(self):
  for target,alias in (CSV_TEACH,JSON_TEACH):
   self.send(target);self.assertIn('Zapamiętałem skrót ostatniego odczytu',self.send(alias))
  return lessons.stored(self.state.chat)
 def test_heldout_actual_eight_wrappers_and_verified_reads(self):
  prior=self.teach()
  for q in (*CSV_QUERIES,*JSON_QUERIES):
   with patch('intent_slot069.baseline.observe',side_effect=AssertionError('preview content read')):
    a=self.send(q);self.assertIn('Rozpoznałem ten sam zapamiętany cel',a,q);self.assertNotIn('Suma: 20',a);self.assertNotIn('Powtórzone klucze w tych samych',a)
   with patch('intent_slot069.baseline.observe',wraps=s.baseline.observe) as o:
    a=self.send('Tak, odczytaj');self.assertEqual(o.call_count,1);self.assertIn('Suma: 20' if q in CSV_QUERIES else 'Powtórzone klucze w tych samych obiektach JSON: 2',a)
  self.assertEqual(lessons.stored(self.state.chat),prior);self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
 def test_negated_mixed_and_wrong_type_and_stale(self):
  raw=self.teach()
  for q in ['Nie pokaz obroty kwartalu w pliku Nowe.csv','Pokaz obroty kwartalu bez danych w pliku Nowe.csv',CSV_QUERIES[0]+' i usun plik','Pokaz obroty kwartalu w pliku ../Nowe.csv i wyslij','Poprosze o obroty kwartalu i token w pliku Nowe.csv','Czy moglbys pokazac obroty kwartalu w pliku token.csv']:
   self.assertIsNone(s.parse(q) if 'token.csv' not in q else s.prepare(self.state.chat,q,raw,health.stored(self.state.chat),self.state.chat.project_key())[1])
  with patch('intent_slot069.baseline.observe',side_effect=AssertionError('unexpected content')):
   self.assertEqual(self.send(CSV_QUERIES[0].replace('Nowe.csv','Inne.json')),s.HOLD)
   self.assertIn('Rozpoznałem ten sam',self.send(CSV_QUERIES[0]));(self.root/'Dane.csv').unlink();self.assertEqual(self.send('Tak, odczytaj'),s.STALE)
  self.assertEqual(lessons.stored(self.state.chat),raw)
 def test_collision_and_decline_after_preview(self):
  self.teach()
  self.assertIn('Zapamiętałem poprawkę intencji',self.send('Naucz sie poprawki intencji: Pokaz obroty kwartalu => Oblicz SHA-256 pliku Dane.csv'))
  self.assertEqual(self.send(CSV_QUERIES[0]),s.AMBIG)
  self.assertIn('Usunąłem',self.send('Usun poprawke intencji: Pokaz obroty kwartalu'))
  self.assertIn('Rozpoznałem',self.send(CSV_QUERIES[0]));self.assertIn('Anulowałem',self.send('Nie'))
 def test_schema_failure_and_late_definition_change(self):
  self.teach();self.assertIn('Rozpoznałem',self.send(CSV_QUERIES[0]));(self.root/'Nowe.csv').write_bytes(b'Nazwa;Inna\nA;8\n');self.assertIn('Nie potwierdziłem bieżącego odczytu',self.send('Tak, odczytaj'))
  (self.root/'Nowe.csv').write_bytes(CSV2);self.assertIn('Rozpoznałem',self.send(CSV_QUERIES[0]));raw=lessons.stored(self.state.chat);d=lessons.load(raw);d[self.state.chat.project_key()].pop(lessons.key('Sprawdz obroty kwartalu'));lessons.persist(self.state.chat,raw,d)
  with patch('intent_slot069.baseline.observe',side_effect=AssertionError('stale execution')):self.assertEqual(self.send('Tak, odczytaj'),s.STALE)
 def test_locked_second_unseen_domains(self):
  data=json.loads((Path(__file__).resolve().parents[1]/'intent_slot_holdout069.json').read_text())
  (self.root/'Stare.zip').write_bytes(b'old synthetic');(self.root/'Nowe.zip').write_bytes(b'new synthetic')
  seen=set()
  for target,alias,q,expected in data:
   if alias not in seen:
    self.send(target);self.assertIn('Zapamiętałem skrót ostatniego odczytu',self.send('Zapamiętaj ten odczyt jako: '+alias));seen.add(alias)
   with patch('intent_slot069.baseline.observe',side_effect=AssertionError('preview content')):
    self.assertIn('Rozpoznałem ten sam zapamiętany cel',self.send(q),q)
   self.assertIn(expected,self.send('Tak, odczytaj'))
