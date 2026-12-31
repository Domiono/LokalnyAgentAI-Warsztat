"""Fixed current host FTS4 lexical baseline, no embedding/model call."""
from pathlib import Path
import tempfile,json,hashlib,sys,time,statistics
from knowledge070 import Scope,Index
from run070 import CountReader,baseline,rows_summary,accepted_ok
SHA='2172c74f7e6e49b8fdfdec87c4c5051d0d418f2adba63a09812814420c4b8f1b'
def main():
 raw=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 d=json.loads(raw);assert len(d['projects'])==4 and len(d['holdout'])==16
 with tempfile.TemporaryDirectory() as t:
  root=Path(t);ix=Index(root/'qa.sqlite');scopes={};rows=[];ms=[]
  try:
   for name,docs in d['projects'].items():
    p=root/name;p.mkdir()
    for path,text in docs.items():
     f=p/path;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(text.encode())
    s=Scope(name,CountReader(p),tuple(docs),True);scopes[name]=s;ix.rebuild(s)
   for c in d['holdout']:
    s=scopes[c['project']];s=s if c.get('authority',True) else Scope(s.project,s.reader,s.manifest,False);start=time.perf_counter();rows.append(baseline(ix,s,c['queries']));ms.append((time.perf_counter()-start)*1000)
   print(json.dumps({'corpus_sha':SHA,'baseline':{**accepted_ok(d['holdout'],rows),'median_ms':statistics.median(ms),'cases':rows_summary(d['holdout'],rows)},'model_inference':False,'authority':False},indent=2))
  finally:ix.close()
if __name__=='__main__':main()
