import tempfile,time,tracemalloc,unittest
from agent import Workspace
from image_diff_compact_fixture069 import files
import image_diff055 as fresh,image_diff_reference069 as legacy
from image_palette055 import decode_opaque
class Compare(unittest.TestCase):
 def test_actual_peak(self):
  fs,mask=files()
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td)
   for n,b in fs.items():(w.root/n).write_bytes(b)
   results=[];peaks=[];times=[]
   for fn in (legacy.run,fresh.run):
    tracemalloc.start();t=time.perf_counter()
    try:results.append(fn(w,'a.png','b.png'));peaks.append(tracemalloc.get_traced_memory()[1]);times.append(time.perf_counter()-t)
    finally:tracemalloc.stop()
   self.assertEqual(*results);self.assertEqual(decode_opaque(results[0][0]),(1024,1024,mask))
   self.assertGreater(peaks[0],peaks[1]+2*1024*1024)
   self.assertEqual(fs,{n:(w.root/n).read_bytes() for n in fs})
   print('actual 1MP compare input bytes',len(fs['a.png'])+len(fs['b.png']),'old/new traced peak',peaks,'elapsed',times,'exact compressed output and RGB/report',results[0][1])
 def test_hold_and_identical(self):
  fs,mask=files()
  for name in ('other.png','oversized.png','alpha.png','broken.png'):
   for fn in (legacy.compare,fresh.compare):
    with self.assertRaises((ValueError,TypeError)):fn(fs['a.png'],fs[name])
  for fn in (legacy.compare,fresh.compare):
   out,report=fn(fs['a.png'],fs['a.png'])
   self.assertEqual(decode_opaque(out),(1024,1024,bytes(len(mask))))
   self.assertIn('0/1048576 (0,0%)',report)
