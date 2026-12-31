import os,tempfile,unittest,time,tracemalloc,hashlib
from pathlib import Path
from agent import Workspace
import zip_compare058 as fresh,zip_compare_reference069 as legacy
from zip_compare_fixture069 import cases,make
class Compare(unittest.TestCase):
 def test_actual_large_comparison_exact_report_and_peak(self):
  fs=cases()
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td)
   for name,raw in fs.items():(w.root/name).write_bytes(raw)
   results=[];peaks=[];elapsed=[]
   for fn in (legacy.run,fresh.run):
    tracemalloc.start();start=time.perf_counter()
    try:results.append(fn(w,"old.zip","new.zip"));peaks.append(tracemalloc.get_traced_memory()[1]);elapsed.append(time.perf_counter()-start)
    finally:tracemalloc.stop()
   self.assertEqual(*results)
   self.assertIn("dodane 1500, usunięte 1500, zmienione 870, zgodne rozmiarem i CRC-32 15631",results[0])
   self.assertEqual(results[0].count("lista skrócona"),3)
   self.assertGreater(peaks[0],peaks[1]+2*1024*1024)
   for name in fs:
    if name not in ("old.zip","new.zip","small-old.zip","small-new.zip"):
     for fn in (legacy.run,fresh.run):
      with self.subTest(name=name,fn=fn.__module__),self.assertRaises((ValueError,OSError)):fn(w,"old.zip",name)
   self.assertEqual(fs,{n:(w.root/n).read_bytes() for n in fs})
   print("ZIP069 actual pair bytes",len(fs["old.zip"]),len(fs["new.zip"]),"old/new traced peak",peaks,"elapsed",elapsed,"exact report",results[0].split("\n")[0],flush=True)
 def test_legacy_index_and_report_parity(self):
  fs=cases();a=fs["small-old.zip"];b=fs["small-new.zip"]
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td);(w.root/"a.zip").write_bytes(a);(w.root/"b.zip").write_bytes(b)
   for raw in (a,b):self.assertEqual(legacy.index(lambda off,n:raw[off:off+n],len(raw)),fresh.index(lambda off,n:raw[off:off+n],len(raw)))
   self.assertEqual(legacy.run(w,"a.zip","b.zip"),fresh.run(w,"a.zip","b.zip"))
