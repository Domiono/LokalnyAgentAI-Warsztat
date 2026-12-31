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
   w=Workspace(td);root=w.root;p=root/"a.txt";initial=b"needle\n";expanded=initial+b"x"*100000
   p.write_bytes(initial);(root/"b.txt").write_bytes(initial)
   original=Path.open;mutation=[]
   def opened(self,*args,**kw):
    if args and args[0]=="rb" and self==p:
     with original(self,"wb") as target:target.write(expanded)
     mutation.append((self.stat().st_size,self.stat().st_ino))
    return original(self,*args,**kw)
   with patch.object(Path,"open",opened):r=w.search("needle",with_locations=True)
   self.assertEqual(len(mutation),1,"real growth hook must fire on canonical Workspace path")
   self.assertEqual(mutation[0][0],len(expanded));self.assertEqual(p.read_bytes(),expanded)
   self.assertEqual((root/"b.txt").read_bytes(),initial)
   print("ProjectSearch069 growth mutation bytes",len(initial),"->",mutation[0][0],flush=True)
   self.assertEqual([x["path"] for x in r["matches"]],["b.txt"])
   self.assertEqual(r["skipped"],1)
 def test_actual_rebound_path_held(self):
  from unittest.mock import patch
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td);root=w.root;p=root/"a.txt";initial=b"needle\n"
   p.write_bytes(initial);(root/"b.txt").write_bytes(initial)
   previous=p.stat();original=Path.open;mutation=[]
   def opened(self,*args,**kw):
    f=original(self,*args,**kw)
    if args and args[0]=="rb" and self==p:
     # Windows can refuse rename on an open handle. Then move the
     # original before reopening replacement; assert actual distinct inode.
     try:p.rename(root/"old.bin");mode="open-handle"
     except PermissionError:
      f.close();p.rename(root/"old.bin");mode="pre-open"
     with original(p,"wb") as target:target.write(initial)
     os.utime(p,ns=(previous.st_atime_ns,previous.st_mtime_ns))
     replacement=p.stat()
     mutation.append((mode,replacement.st_ino,replacement.st_size,replacement.st_mtime_ns))
     if mode=="pre-open":return original(p,*args,**kw)
    return f
   with patch.object(Path,"open",opened):r=w.search("needle",with_locations=True)
   self.assertEqual(len(mutation),1,"real replacement hook must fire on canonical Workspace path")
   mode,inode,size,mtime=mutation[0]
   self.assertNotEqual(inode,previous.st_ino)
   self.assertEqual(size,previous.st_size);self.assertEqual(mtime,previous.st_mtime_ns)
   self.assertEqual((root/"old.bin").stat().st_ino,previous.st_ino)
   self.assertEqual((root/"old.bin").read_bytes(),initial)
   self.assertEqual(p.read_bytes(),initial);self.assertEqual((root/"b.txt").read_bytes(),initial)
   print("ProjectSearch069 replacement mutation",mode,"distinct file identity",flush=True)
   self.assertEqual([x["path"] for x in r["matches"]],["b.txt"])
   self.assertEqual(r["skipped"],1)
if __name__=="__main__":unittest.main()
