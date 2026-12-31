import unittest
from unittest.mock import patch
import supervise
def proc(pid,name,rss,hwm,tick):
 return f'VmRSS:\t{rss} kB\nVmHWM:\t{hwm} kB\n{pid} ({name}) '+ ' '.join(['S']+['0']*18+[str(tick)])+'\n'
class Gate(unittest.TestCase):
 def test_aggregate(self):
  with patch.object(supervise,'adb',side_effect=['available=4500000\nhost=12\nworker=13\n',proc(13,'pl.bob.capie2b:worker',100000,120000,56),proc(12,'pl.bob.capie2b',50000,60000,54)]):
   s=supervise.sample();self.assertEqual((s['pid'],s['host_pid'],s['aggregate_vmhwm_kb']),(13,12,180000))
 def test_multiple_or_unreadable(self):
  for raw in ('available=4000000\nhost=12\nworker=13 14\n','available=4000000\nhost=13\nworker=13\n','available=4000000\nhost=\nworker=13\n'):
   with patch.object(supervise,'adb',return_value=raw),self.assertRaises(RuntimeError):supervise.sample()
 def test_worker_gone(self):
  with patch.object(supervise,'adb',return_value='available=4500000\nhost=12\nworker=\n'):
   self.assertEqual(supervise.sample()['pid'],0)
if __name__=='__main__':unittest.main()
