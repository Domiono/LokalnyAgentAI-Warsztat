import tempfile,time,tracemalloc,unittest
from agent import Workspace
import obj_audit059 as fresh,obj_audit_reference069 as legacy
from obj_compact_fixture069 import files
class ObjCompact(unittest.TestCase):
 def test_actual_large_report_peak(self):
  fs=files()
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td)
   for n,b in fs.items():(w.root/n).write_bytes(b)
   results=[];peaks=[];times=[]
   for fn in (legacy.run,fresh.run):
    tracemalloc.start();t=time.perf_counter()
    try:results.append(fn(w,'large.obj'));peaks.append(tracemalloc.get_traced_memory()[1]);times.append(time.perf_counter()-t)
    finally:tracemalloc.stop()
   self.assertEqual(*results);self.assertGreater(peaks[0],peaks[1]*2);self.assertGreater(peaks[0]-peaks[1],5*1024*1024)
   self.assertEqual(fs,{n:(w.root/n).read_bytes() for n in fs})
   print('actual OBJ bytes',len(fs['large.obj']),'old/new traced peak',peaks,'elapsed',times,'exact report',results[0])
 def test_exact_matrix_and_limits(self):
  for n,b in files().items():
   if n=='bad.obj':continue
   text=b.decode('utf-8-sig')
   self.assertEqual(legacy.report(text),fresh.report(text),n)
  for text in ('# only','v 0 0 0\\','f '+'1 '*8001,'v 0 0 0\n'*50001,('f '+'1 '*500+'\n')*401,'#'*2000001):
   for fn in (legacy.report,fresh.report):
    with self.assertRaises(ValueError):fn(text)
