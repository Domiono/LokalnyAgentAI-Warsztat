import unittest
from unittest.mock import patch
import supervise
class Gate(unittest.TestCase):
 def test_sample(self):
  with patch.object(supervise,'adb',side_effect=['5200000\n123\n','VmRSS:\t100000 kB\nVmHWM:\t110000 kB\n123 (pl.bob.capimodel:worker) '+ ' '.join(['S']+['0']*18+['456'])+'\n']):
   r=supervise.sample();self.assertEqual((r['pid'],r['start_ticks'],r['vmhwm_kb']),(123,456,110000))
 def test_multiple_or_unreadable(self):
  with patch.object(supervise,'adb',return_value='5100000\n123 124\n'):
   with self.assertRaises(RuntimeError):supervise.sample()
  with patch.object(supervise,'adb',side_effect=['5200000\n123\n','VmRSS:\t100000 kB\n']):
   with self.assertRaises(RuntimeError):supervise.sample()
 def test_worker_gone(self):
  with patch.object(supervise,'adb',return_value='5100000\n'):
   self.assertEqual(supervise.sample()['pid'],0)
if __name__=='__main__':unittest.main()
