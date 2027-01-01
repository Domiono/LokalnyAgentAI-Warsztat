"""Actual local owned-child test, synthetic only. No model or network."""
import os,signal,subprocess,sys,time,unittest
from unittest.mock import patch
import guard_run as g
class PidfdTests(unittest.TestCase):
 def test_owned_kill_only(self):
  g.require_pidfd()
  p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(20)'],start_new_session=True)
  q=subprocess.Popen([sys.executable,'-c','import time;time.sleep(20)'],start_new_session=True)
  a=g.OwnedChild(p);b=g.OwnedChild(q)
  try:
   self.assertFalse(a.exited());a.terminate();self.assertEqual(a.reap(),-signal.SIGKILL)
   self.assertFalse(b.exited(),'unrelated sibling must not be signalled')
   a.terminate() # Exact exited pidfd is no-op, cannot reach reused numeric PID.
  finally:
   b.terminate();self.assertEqual(b.reap(),-signal.SIGKILL);a.close();b.close()
 def test_unavailable_unknown_fail_closed(self):
  with patch.object(os,'pidfd_open',None):
   with self.assertRaises(RuntimeError):g.require_pidfd()
  with patch.object(os,'pidfd_open',side_effect=OSError('unavailable kernel')):
   with self.assertRaises(OSError):g.require_pidfd()
  p=subprocess.Popen([sys.executable,'-c','pass']);p.wait()
  with self.assertRaises(RuntimeError):g.OwnedChild(p)
 def test_guard_detects_descendant_no_signal(self):
  # Trusted helper creates a short-lived synthetic process; cannot signal
  # it from guard. Parent PIDfd holds exactly parent. Child exits naturally.
  code='import subprocess,sys,time;p=subprocess.Popen([sys.executable,"-c","import time;time.sleep(.4)"]);print(p.pid,flush=True);time.sleep(10)'
  p=subprocess.Popen([sys.executable,'-c',code],stdout=subprocess.PIPE,text=True,start_new_session=True)
  a=g.OwnedChild(p);child=int(p.stdout.readline())
  try:
   guard=g.Guard(a,time.monotonic()+5);guard.start()
   self.assertEqual(a.reap(),-signal.SIGKILL)
   m=guard.finish();self.assertTrue(m['unexpected_process_observed']);self.assertEqual(m['guard_failure'],'unexpected descendant/group member')
   self.assertTrue(os.path.exists('/proc/'+str(child)),'descendant was not group-killed')
  finally:
   a.close();p.stdout.close()
 def test_guard_deadline(self):
  p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(20)'],start_new_session=True);a=g.OwnedChild(p);guard=g.Guard(a,time.monotonic()-1)
  try:
   guard.start();self.assertEqual(a.reap(),-signal.SIGKILL);m=guard.finish();self.assertEqual(m['guard_failure'],'arm deadline');self.assertFalse(m['termination_unconfirmed'])
  finally:a.close()
if __name__=='__main__':unittest.main(verbosity=2)
