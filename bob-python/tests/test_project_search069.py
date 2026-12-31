import hashlib,json,os,sys,tempfile,time,tracemalloc,unittest,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from agent import Workspace
from project_search_reference069 import search as old_search
from project_search_fixture069 import fixture
class TestProjectSearch069(unittest.TestCase):
 def test_actual_project_parity_and_memory(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);files=fixture()
   for name,raw in files.items():
    p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
   w=Workspace(root)
   for query in ("bob_needle","STRASSE","ΟΣ","not_in_project","another name","begin"):
    for loc in (False,True):
     expected=old_search(w,query,"src",with_locations=loc);actual=w.search(query,"src",with_locations=loc)
     self.assertEqual(expected,actual,(query,loc))
   # Whole real search over all source files; same exact result, no matches.
   peaks={"old":[],"new":[]};timings={"old":[],"new":[]}
   for i in range(3):
    for which,fn in (("old",lambda:old_search(w,"never_present","src",with_locations=True)),("new",lambda:w.search("never_present","src",with_locations=True))):
     tracemalloc.start();t=time.perf_counter();r=fn();timings[which].append(time.perf_counter()-t);peaks[which].append(tracemalloc.get_traced_memory()[1]);tracemalloc.stop()
     if which=="old":before=r
     else:self.assertEqual(before,r)
   med={k:statistics.median(v) for k,v in peaks.items()}
   elapsed={k:statistics.median(v) for k,v in timings.items()}
   print("ProjectSearch069 actual source bytes",sum(len(v) for v in files.values()),"peak",med,"elapsed",elapsed,"result",before,flush=True)
   self.assertGreater(med["old"],med["new"]*2)
   self.assertGreater(elapsed["old"],elapsed["new"]*1.5)
   self.assertEqual(files,{k:(root/k).read_bytes() for k in files})
 def test_actual_growth_bounded(self):
  # A file changes between initial stat and open; skip instead of reading
  # expanded data, stable sibling still found. Real file edit is test-owned.
  from unittest.mock import patch
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);p=root/"a.txt";p.write_text("needle\n");(root/"b.txt").write_text("needle\n");w=Workspace(root)
   original=Path.open
   def opened(self,*args,**kw):
    if self==p and args and args[0]=="rb":
     with original(self,"wb") as target:target.write(b"needle\n"+b"x"*100000)
    return original(self,*args,**kw)
   with patch.object(Path,"open",opened):r=w.search("needle",with_locations=True)
   self.assertEqual([x["path"] for x in r["matches"]],["b.txt"])
   self.assertEqual(r["skipped"],1)
 def test_actual_rebound_path_held(self):
  from unittest.mock import patch
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);p=root/"a.txt";p.write_text("needle\n");(root/"b.txt").write_text("needle\n");w=Workspace(root)
   original=Path.open
   def opened(self,*args,**kw):
    f=original(self,*args,**kw)
    if self==p and args and args[0]=="rb":
     # Rename an already-open file only on platforms where the standard
     # open handle permits it. Windows uses a pre-open replacement below.
     try:p.rename(root/"old.bin")
     except PermissionError:
      f.close();p.rename(root/"old.bin")
      with original(p,"wb") as target:target.write(b"changed")
      return original(p,*args,**kw)
     with original(p,"wb") as target:target.write(b"changed")
    return f
   with patch.object(Path,"open",opened):r=w.search("needle",with_locations=True)
   self.assertEqual([x["path"] for x in r["matches"]],["b.txt"])
   self.assertEqual(r["skipped"],1)
if __name__=="__main__":unittest.main()
