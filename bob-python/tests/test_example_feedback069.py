import tempfile,unittest,json
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,example_feedback069 as f,example_repair059 as r,example_memory059 as m
from test_goal_flow068 import NoModel
SRC=b'def f(x,y):\n return x + y\n'
SEED='Zapisz testy w f.py dla 2 i 3 wynik 5 oraz 4 i 4 wynik 10 oraz 5 i 6 wynik 9 oraz 1 i 2 wynik 3'
RUN='Powtórz testy w f.py'
class Feedback(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.p=Path(self.t.name)/'f.py';self.p.write_bytes(SRC);self.db=Memory(':memory:');self.w=Workspace(self.t.name);self.s=gui.State(self.w,self.db,NoModel())
 def tearDown(self):self.db.db.close();self.t.cleanup()
 def send(self,q):
  with patch('research.run',side_effect=AssertionError('network')):return self.s.action('chat_send',{'text':q})['answer']
 def rows(self):return list(m.checked(r.stored(self.s.chat)).values())[0][1]
 def test_actual_two_user_corrections_with_prior_pass_preserved(self):
  self.assertIn('Zaliczone 2/4',self.send(SEED));old=self.rows();self.assertIn(f.KEY,self.s.chat.last_anchor())
  self.assertEqual(self.send('Nie, oczekiwany wynik tej próby to 8'),f.HOLD)
  self.assertEqual(self.rows(),old)
  self.assertEqual(self.send('W próbie 2 oczekiwany wynik to 7, zapamiętaj'),f.DIFFERENT);self.assertEqual(self.rows(),old)
  self.assertIn('Zaliczone 3/4',self.send('W próbie 2 oczekiwany wynik to 8, zapamiętaj'));self.assertEqual(self.rows()[1],['4','4','8']);self.assertEqual(self.rows()[0],old[0]);self.assertEqual(self.rows()[3],old[3])
  self.assertIn('Zaliczone 4/4',self.send('Nie, oczekiwany wynik tej próby to 11'));self.assertEqual(self.rows(),[old[0],['4','4','8'],['5','6','11'],old[3]]);self.assertEqual(self.p.read_bytes(),SRC);self.assertFalse(self.w.pending)
  self.assertIn('Zaliczone 4/4',self.send(RUN))
 def test_source_and_intervening_and_wrong_ordinal(self):
  self.send(SEED);old=r.stored(self.s.chat)
  self.assertEqual(self.send('W próbie 1 oczekiwany wynik to 5, zapamiętaj'),f.HOLD)
  self.p.write_bytes(SRC+b'\n')
  self.assertEqual(self.send('W próbie 2 oczekiwany wynik to 8, zapamiętaj'),f.HOLD);self.assertEqual(r.stored(self.s.chat),old)
  self.p.write_bytes(SRC);self.send(RUN);self.send('Przelicz 72 km/h na m/s')
  self.assertEqual(self.send('W próbie 2 oczekiwany wynik to 8, zapamiętaj'),f.HOLD);self.assertEqual(r.stored(self.s.chat),old)
 def test_midcheck_test_memory_race(self):
  self.send(SEED);old=r.stored(self.s.chat)
  orig=f.proposal
  def raced(*args):
   out=orig(*args);self.s.chat.db.execute("UPDATE chat_options SET value=? WHERE name=?",('{}',m.KEY));return out
  with patch('example_feedback069.proposal',side_effect=raced):self.assertEqual(self.send('W próbie 2 oczekiwany wynik to 8, zapamiętaj'),f.HOLD)
  self.assertEqual(r.stored(self.s.chat),'{}');self.assertEqual(self.p.read_bytes(),SRC)
 def test_guard_request(self):
  for q in ['W próbie 2 oczekiwany wynik to 8','W próbie 2 oczekiwany wynik to 8, zapamiętaj i uruchom','Nie chodzi o wynik tej próby','W próbie 13 oczekiwany wynik to 8, zapamiętaj']:
   self.assertIsNone(f.request(q))
  self.assertEqual(self.send('Nie, oczekiwany wynik tej próby to 11'),f.HOLD)
