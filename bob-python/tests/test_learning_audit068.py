import json,tempfile,unittest,sqlite3
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from test_goal_flow068 import NoModel
import learning_audit068 as audit
class LearningAuditTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.mem=Memory(':memory:');self.state=State(Workspace(self.root),self.mem,NoModel())
  (self.root/'secret-marker.txt').write_text('never read this',encoding='utf-8')
 def tearDown(self):self.mem.db.close();self.tmp.cleanup()
 def send(self,q):return self.state.action('chat_send',{'text':q})['answer']
 def raw(self):return self.mem.db.execute('SELECT value FROM chat_options WHERE name=?',(audit.KEY,)).fetchone()[0]
 def test_actual_synthetic_run_and_regression_not_user_data(self):
  self.assertIn('Nie mam zapisanego',self.send('Pokaż ostatni test nauki'))
  with patch.object(audit.lessons,'stored',wraps=audit.lessons.stored) as seen:
   answer=self.send('Sprawdź własną naukę');self.assertIn('12/12',answer);self.assertTrue(seen.call_count)
   self.assertTrue(all(call.args[0].s.w.root!=self.root for call in seen.call_args_list))
  raw=self.raw();self.assertEqual(audit.load(raw)[0][2],[1]*12);self.assertNotIn('secret-marker',raw);self.assertNotIn('Miejska',raw);self.assertNotIn('Suma',raw)
  self.assertEqual(self.mem.db.execute("SELECT name FROM chat_options WHERE name IN ('intent_corrections066','read_feedback067')").fetchall(),[])
  original=audit.lessons.baseline.observe
  def faulty(w,plan):return [] if plan[0][0]=='csv' else original(w,plan)
  with patch.object(audit.lessons.baseline,'observe',side_effect=faulty):answer=self.send('Sprawdź własną naukę')
  self.assertIn('6/12',answer);self.assertIn('UWAGA — pogorszenie',answer);self.assertIn('Nieudane: CSV: potwierdzenie lekcji',answer);self.assertIn('HOLD',answer)
  self.assertEqual(audit.load(self.raw())[0][2],[0]+[-1]*5+[1]*6);self.assertEqual(audit.load(self.raw())[1][2],[1]*12)
  self.state=State(Workspace(self.root),self.mem,NoModel());self.assertEqual(self.send('Pokaż ostatni test nauki'),answer)
  self.assertIn('12/12',self.send('Sprawdź własną naukę'));self.assertEqual(len(audit.load(self.raw())),2)
  self.assertEqual((self.root/'secret-marker.txt').read_text(encoding='utf-8'),'never read this')
 def test_same_total_regression_and_invalid_store(self):
  old=[1]*6+[0]+[-1]*5;new=[0]+[-1]*5+[1]*6
  self.assertIn('UWAGA — pogorszenie: CSV: potwierdzenie lekcji',audit.report([[audit.SUITE,1730000000001,new],[audit.SUITE,1730000000000,old]]))
  self.mem.db.execute('INSERT INTO chat_options VALUES(?,?)',(audit.KEY,'{"private":"untrusted"}'));self.mem.db.commit();self.assertEqual(self.send('Sprawdź własną naukę'),audit.BAD);self.assertEqual(self.raw(),'{"private":"untrusted"}')
  self.assertIn('Usunąłem tylko oceny',self.send('Usuń wyniki testu nauki'));self.assertIn('Nie mam zapisanego',self.send('Pokaż ostatni test nauki'))
 def test_fixed_suite_invariant_no_failure_claim(self):
  self.assertEqual(audit.evaluate(),[1]*12)
  self.assertFalse(audit.lessons.phrase_ok('Sprawdź własną naukę'))
  with self.assertRaises(ValueError):audit.load(json.dumps([[audit.SUITE,1730000000000,[0]+[1]*11]]))
  for v in [True,'1',2,None]:
   with self.assertRaises(ValueError):audit.load(json.dumps([[audit.SUITE,1730000000000,[v]+[1]*11]]))
