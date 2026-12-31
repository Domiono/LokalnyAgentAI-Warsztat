import tempfile,json,hashlib,unittest
from pathlib import Path
from unittest.mock import patch
import gui,goal_flow068 as g,goal_recheck069 as r
from agent import Workspace,Memory
from test_goal_flow068 import NoModel
from named_role_fixture069 import STEPS
from paired_reuse_fixture069 import FILES,MUTATION,HASH_BYTES
Q=STEPS[0][0];RECHECK='Ten wynik się nie zgadza, sprawdź ponownie'
class Recheck(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
  for n,b in FILES.items():(self.root/n).write_bytes(b)
  self.m=Memory(':memory:');self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):self.m.db.close();self.temp.cleanup()
 def send(self,q):
  with patch('research.run',side_effect=AssertionError('unexpected network')):return self.state.action('chat_send',{'text':q})['answer']
 def cp(self):return g.ChatStore(self.state.chat).load()
 def test_changed_fresh_and_unchanged_and_historical_replay(self):
  self.assertIn('3/3 ma odczyt',self.send(Q));old=self.cp();scope=g.stored_scope(self.state.chat)
  (self.root/'Logo.png').write_bytes(HASH_BYTES);(self.root/'Ustawienia.json').write_bytes(MUTATION)
  with patch('goal_flow068.legacy_plan.step_report',wraps=g.legacy_plan.step_report) as observer:
   a=self.send(RECHECK);self.assertEqual(observer.call_count,3)
  self.assertIn('Świeża kontrola: 3/3',a);self.assertIn('Różne raporty: 2',a);self.assertIn(hashlib.sha256(HASH_BYTES).hexdigest(),a);self.assertIn('Powtórzone klucze w tych samych obiektach JSON: 3',a)
  self.assertNotEqual(self.cp(),old);self.assertEqual(g.stored_scope(self.state.chat),scope)
  current=self.cp()
  with patch('goal_flow068.legacy_plan.step_report',side_effect=AssertionError('historical replay reads')):
   a=self.send('Wznów plan');self.assertIn(hashlib.sha256(HASH_BYTES).hexdigest(),a);self.assertIn('z czasu wcześniejszego odczytu',a);self.assertEqual(self.cp(),current)
  self.assertIn('Różne raporty: 0',self.send('Sprawdź jeszcze raz ten wynik'))
 def test_failure_retains_complete_historical_checkpoint(self):
  self.send(Q);old=self.cp();scope=g.stored_scope(self.state.chat)
  (self.root/'ModelA.glb').write_bytes(b'invalid')
  a=self.send(RECHECK);self.assertEqual(a,r.HOLD);self.assertEqual(self.cp(),old);self.assertEqual(g.stored_scope(self.state.chat),scope)
  (self.root/'ModelA.glb').write_bytes(FILES['ModelA.glb'])
  self.assertIn('Świeża kontrola: 3/3',self.send('Sprawdź ponownie ten wynik'))
 def test_preflight_missing_and_scope_race(self):
  self.send(Q);old=self.cp();scope=g.stored_scope(self.state.chat)
  (self.root/'Ustawienia.json').unlink()
  with patch('goal_flow068.legacy_plan.step_report',side_effect=AssertionError('partial read')):
   self.assertEqual(self.send(RECHECK),r.HOLD)
  self.assertEqual(self.cp(),old);(self.root/'Ustawienia.json').write_bytes(FILES['Ustawienia.json'])
  original=g.legacy_plan.step_report
  def raced(*args):
   ans=original(*args)
   # Inject a different saved scope after a real read. Do not overwrite it.
   with self.state.chat.db:self.state.chat.db.execute("DELETE FROM chat_options WHERE name=?",(g.SCOPE_KEY,))
   return ans
  with patch('goal_flow068.legacy_plan.step_report',side_effect=raced) as obs:
   self.assertEqual(self.send(RECHECK),r.HOLD);self.assertEqual(obs.call_count,1)
  self.assertEqual(self.cp(),old);self.assertIsNone(g.stored_scope(self.state.chat))
 def test_no_wrong_commands(self):
  for q in ['Nie sprawdz ponownie ten wynik','Sprawdź ponownie ten wynik i wyślij','Czy sprawdzisz ponownie ten wynik?','Sprawdź ponownie ten wynik na innym projekcie']:
   self.assertFalse(r.request(q))
  self.assertEqual(self.send('Sprawdź ponownie ten plan'),r.HOLD);self.assertIsNone(self.cp())
 def test_cancel_retains_last_completed(self):
  from contextlib import contextmanager
  self.send(Q);old=self.cp();called=[]
  @contextmanager
  def stop():
   yield lambda:bool(called)
  original=g.legacy_plan.step_report
  def once(*args):
   called.append(1);return original(*args)
  with patch('research_stop059.local_goal_window068',stop),patch('goal_flow068.legacy_plan.step_report',side_effect=once):
   self.assertEqual(self.send(RECHECK),r.HOLD)
  self.assertEqual(called,[1]);self.assertEqual(self.cp(),old)
