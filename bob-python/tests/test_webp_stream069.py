import io,tempfile,unittest,time,tracemalloc
from agent import Workspace
from webp_stream_fixture069 import files
import webp_stream_reference069 as legacy,webp_info059 as fresh
class Short(io.BytesIO):
 def read(self,n=-1):
  assert 0<=n<=65536
  return super().read(min(n,7))
class Stream(unittest.TestCase):
 def test_actual_large_file_peak(self):
  good,bad=files()
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td)
   for n,b in good.items():(w.root/n).write_bytes(b)
   results=[];peaks=[];times=[]
   for fn in (legacy.run,fresh.run):
    tracemalloc.start();t=time.perf_counter()
    try:results.append(fn(w,'large.webp'));peaks.append(tracemalloc.get_traced_memory()[1]);times.append(time.perf_counter()-t)
    finally:tracemalloc.stop()
   self.assertEqual(*results);self.assertGreater(peaks[0],peaks[1]+6*1024*1024);self.assertTrue(results[0].startswith('WebP: 16 × 12'))
   self.assertEqual(good,{n:(w.root/n).read_bytes() for n in good})
   print('actual WebP bytes',len(good['large.webp']),'old/new traced peak',peaks,'elapsed',times,'exact report')
 def test_strict_stream_and_bytes_contract(self):
  good,bad=files()
  for name,body in good.items():
   self.assertEqual(legacy.inspect(body),fresh.inspect(body),name)
   self.assertEqual(legacy.report(body),fresh.report_stream(Short(body)),name)
  for name,body in bad.items():
   for fn in (legacy.inspect,fresh.inspect,lambda b:fresh.report_stream(Short(b))):
    with self.subTest(name=name,fn=fn),self.assertRaises(ValueError):fn(body)
