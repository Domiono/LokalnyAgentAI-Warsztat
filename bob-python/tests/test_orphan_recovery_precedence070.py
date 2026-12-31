"""Actual current-orphan receipt owner vs irrelevant/foreign/stale recovery."""
import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,artifact_receipt068 as receipt,derived_goal068 as derived
from test_derived_goal068 import RAW,Q,NoModel
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)/'project';self.root.mkdir();(self.root/'grafika.png').write_bytes(RAW);self.mem=Memory(':memory:');self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.tmp.cleanup()
 def send(self,t):
  with patch('research.run',side_effect=AssertionError('no network')),patch('public_web.read_url',side_effect=AssertionError('no public read')):return self.state.action('chat_send',{'text':t})['answer']
 def actual_crash(self):
  with patch.object(receipt,'verify',side_effect=SystemExit('after real publication')):
   with self.assertRaises(SystemExit):self.send(Q)
  self.assertEqual(self.state.chat.history()[-1]['role'],'user');self.assertEqual(receipt.load(receipt.ChatStore(self.state.chat))['phase'],'writing');self.assertTrue((self.root/'mini.png').exists())
  return (self.root/'mini.png').read_bytes(),receipt.load(receipt.ChatStore(self.state.chat))
 def test_exact_orphan_current_receipt_recovers_without_replay(self):
  raw,old=self.actual_crash()
  with patch.object(derived,'publish',side_effect=AssertionError('no replay')):self.assertIn('Sprawdziłem istniejącą kopię mini.png',self.send('Sprawdź zapis kopii'))
  self.assertEqual((self.root/'mini.png').read_bytes(),raw);self.assertEqual((self.root/'grafika.png').read_bytes(),RAW);self.assertEqual(receipt.load(receipt.ChatStore(self.state.chat))['phase'],'verified')
 def test_unrelated_orphan_does_not_authorize_saved_old_receipt(self):
  raw,old=self.actual_crash();self.state.chat.add('user','Opowiedz o obcym temacie bez zapisanego wyniku.')
  with patch.object(derived,'observe',side_effect=AssertionError('no unrelated read')),patch.object(derived,'publish',side_effect=AssertionError('no replay')):
   result=self.send('Sprawdź zapis kopii');self.assertNotIn('Sprawdziłem istniejącą kopię',result);self.assertIn('Nie mam potwierdzonego zapisu',result)
  self.assertEqual(receipt.load(receipt.ChatStore(self.state.chat)),old);self.assertEqual((self.root/'mini.png').read_bytes(),raw)
 def test_other_project_does_not_authorize_cross_project_orphan(self):
  raw,old=self.actual_crash();other=Path(self.tmp.name)/'foreign';other.mkdir();(other/'grafika.png').write_bytes(RAW);self.state.w=Workspace(other)
  with patch.object(derived,'observe',side_effect=AssertionError('no wrong project read')),patch.object(derived,'publish',side_effect=AssertionError('no replay')):
   result=self.send('Sprawdź zapis kopii');self.assertNotIn('Sprawdziłem istniejącą kopię',result);self.assertIn('Nie mam potwierdzonego zapisu',result)
  self.assertEqual(receipt.load(receipt.ChatStore(self.state.chat)),old);self.assertEqual((self.root/'mini.png').read_bytes(),raw);self.assertFalse((other/'mini.png').exists())
 def test_unrelated_later_generic_approval_never_revives_followup_receipt(self):
  self.assertIn('Zapisano nową kopię',self.send(Q));self.send('Teraz zejdź do połowy rozmiaru')
  with patch.object(receipt,'verify',side_effect=SystemExit('after real followup publication')):
   with self.assertRaises(SystemExit):self.send('tak')
  old=receipt.load(receipt.ChatStore(self.state.chat));raw=(self.root/old['spec']['output']).read_bytes()
  self.state.chat.result('Niezwiązana rozmowa o podróży.',anchor={'kind':'writing'});self.state.chat.add('user','tak')
  with patch.object(derived,'observe',side_effect=AssertionError('no read from generic unrelated approval')),patch.object(derived,'publish',side_effect=AssertionError('no replay')):
   result=self.send('Sprawdź zapis kopii');self.assertNotIn('Sprawdziłem istniejącą kopię',result);self.assertIn('Nie mam potwierdzonego zapisu',result)
  self.assertEqual(receipt.load(receipt.ChatStore(self.state.chat)),old);self.assertEqual((self.root/old['spec']['output']).read_bytes(),raw)
if __name__=='__main__':unittest.main()
