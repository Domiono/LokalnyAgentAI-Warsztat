import os,time,tracemalloc,tempfile,unittest,random
from pathlib import Path
from agent import Workspace
import crash_compare062 as new,crash_compare_reference069 as old
from crash_scan_fixture069 import cases
class CrashScan(unittest.TestCase):
 def test_actual_log_pair_exact_evidence_memory(self):
  fs=cases()
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td)
   for name,b in fs.items():(w.root/name).write_bytes(b)
   results=[];peaks=[];elapsed=[]
   for fn in (old.run_evidence,new.run_evidence):
    tracemalloc.start();start=time.perf_counter()
    try:results.append(fn(w,"old.log","new.log"));peaks.append(tracemalloc.get_traced_memory()[1]);elapsed.append(time.perf_counter()-start)
    finally:tracemalloc.stop()
   self.assertEqual(*results);self.assertEqual(results[0][1],list(range(6)))
   self.assertIn("pierwszy log 90000 wierszy, drugi 90000 wierszy",results[0][0])
   self.assertGreater(peaks[0],peaks[1]+4*1024*1024)
   for name in ("mixed.log","empty.log","blank.log","control.log"):
    self.assertEqual(old.run_evidence(w,"empty.log",name),new.run_evidence(w,"empty.log",name))
   for name in ("key.log","binary.log","badutf8.log","many.log","large.log"):
    for fn in (old.run_evidence,new.run_evidence):
     with self.subTest(name=name,fn=fn.__module__),self.assertRaises((ValueError,UnicodeError,OSError)):fn(w,"empty.log",name)
   self.assertEqual(fs,{n:(w.root/n).read_bytes() for n in fs})
   print("Crash069 actual source bytes",len(fs["old.log"]),len(fs["new.log"]),"old/new traced peak",peaks,"elapsed",elapsed,"exact report/category IDs",results[0][1],flush=True)
 def test_word_boundaries_and_line_separator_fuzz(self):
  r=random.Random(69062)
  words=["SIGSEGV","sIgSeGv","_SIGSEGV","éSIGSEGV","SIGSEGV9","SIGABRT","out of memory","ANR in","x","", "Parse Error","VK_ERROR_DEVICE_LOST","GL_OUT_OF_MEMORY","FileNotFoundException"]
  separators=["\r","\n","\r\n","\v","\f","\x1c","\x1d","\x1e","\x85","\u2028","\u2029"," ","","_"]
  for _ in range(500):
   s="".join(r.choice(words)+r.choice(separators) for i in range(r.randrange(20)))
   self.assertEqual(old.scan(s),new.scan(s),repr(s))
