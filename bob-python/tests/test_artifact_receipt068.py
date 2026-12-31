"""Real synthetic PNG bytes and durable existing SQLite store; no model/network."""
import hashlib,json,os,sqlite3,subprocess,sys,tempfile,time,unittest
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
import artifact_receipt068 as receipt,goal_contract068 as contract
from material_jobs import png_bytes
from resize_png055 import resize
ROOT=Path(__file__).resolve().parents[1]
CHILD=r'''
import hashlib,json,os,sys,sqlite3,tempfile,time
from pathlib import Path
from types import SimpleNamespace
from contextlib import closing
import artifact_receipt068 as r
from image_palette055 import decode_opaque
root=Path(os.environ['QA_ROOT']);mode=sys.argv[1];s=json.loads((root/'spec.json').read_text());source=root/s['source'];output=root/s['output']
with closing(sqlite3.connect(root/'memory.sqlite',timeout=10)) as db:
 db.execute('CREATE TABLE IF NOT EXISTS chat_options(name TEXT PRIMARY KEY,value TEXT)');db.commit();store=r.ChatStore(SimpleNamespace(db=db))
 if mode.startswith('crash'):
  r.prepare(store,s);r.begin_write(store,s)
  if mode=='crash_after_publish':
   from resize_png055 import resize
   raw,*_=resize(source.read_bytes(),32);assert hashlib.sha256(raw).hexdigest()==s['output_sha']
   fd,name=tempfile.mkstemp(prefix='.new-',dir=root)
   with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
   # Same no-replace technique as existing pinned model publication.
   if os.name=='nt':os.rename(name,output)
   else:os.link(name,output);os.unlink(name)
  os._exit(73)
 elif mode=='recover':
  def observe():
   a=source.read_bytes();b=output.read_bytes();w,h,_=decode_opaque(b)
   return dict(project=s['project'],source=s['source'],source_sha=hashlib.sha256(a).hexdigest(),output=s['output'],output_sha=hashlib.sha256(b).hexdigest(),size=len(b),width=w,height=h)
  row=r.verify(store,s,observe,recovery=True);print(json.dumps(row),flush=True)
  try:r.begin_write(store,s)
  except ValueError:pass
  else:raise AssertionError('duplicate write claim')
 elif mode=='race':
  start=root/'race-start'
  while not start.exists():time.sleep(.01)
  try:r.begin_write(store,s)
  except ValueError:sys.exit(3)
  sys.exit(0)
'''
class Receipt(unittest.TestCase):
 def fixture(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);p=Path(td.name);src=png_bytes(64,64,bytes([40,90,120])*64*64,3);out,*_=resize(src,32)
  (p/'Input.png').write_bytes(src);s=receipt.spec('a'*64,'b'*64,'c'*64,'Input.png',hashlib.sha256(src).hexdigest(),'Output.png',hashlib.sha256(out).hexdigest(),len(out),32,32);(p/'spec.json').write_text(json.dumps(s));env={**os.environ,'QA_ROOT':td.name,'HOME':td.name,'USERPROFILE':td.name};return p,s,src,out,env
 def child(self,env,mode):return subprocess.run([sys.executable,'-c',CHILD,mode],cwd=ROOT,env=env,capture_output=True,text=True,timeout=20)
 def store(self,p):
  db=sqlite3.connect(p/'memory.sqlite',timeout=10);self.addCleanup(db.close);db.execute('CREATE TABLE IF NOT EXISTS chat_options(name TEXT PRIMARY KEY,value TEXT)');db.commit();return receipt.ChatStore(SimpleNamespace(db=db))
 def test_actual_crash_after_atomic_publish_recovery_exact_bytes_no_duplicate(self):
  p,s,src,out,env=self.fixture();proc=self.child(env,'crash_after_publish');self.assertEqual(proc.returncode,73,proc.stderr);self.assertEqual((p/'Output.png').read_bytes(),out);before=receipt.load(self.store(p));self.assertEqual(before['phase'],'writing');mtime=(p/'Output.png').stat().st_mtime_ns
  proc=self.child(env,'recover');self.assertEqual(proc.returncode,0,proc.stderr);row=json.loads(proc.stdout);self.assertEqual(row['phase'],'verified');self.assertTrue(row['recovered']);self.assertEqual(row['spec'],s);self.assertEqual((p/'Input.png').read_bytes(),src);self.assertEqual((p/'Output.png').read_bytes(),out);self.assertEqual((p/'Output.png').stat().st_mtime_ns,mtime);self.assertEqual(set(p.glob('*.png')), {p/'Input.png',p/'Output.png'})
  print('Actual process died after atomic new PNG publication; restart verifies exact existing bytes + decoded 32x32 without rerunning resize/write; duplicate claim held')
 def test_actual_crash_before_output_or_existing_mismatch_never_recreates(self):
  for mismatch in (False,True):
   with self.subTest(mismatch=mismatch):
    p,s,src,out,env=self.fixture();proc=self.child(env,'crash_before_output');self.assertEqual(proc.returncode,73,proc.stderr)
    if mismatch:(p/'Output.png').write_bytes(b'other existing bytes')
    proc=self.child(env,'recover');self.assertEqual(proc.returncode,0,proc.stderr);self.assertEqual(json.loads(proc.stdout)['phase'],'blocked');self.assertEqual((p/'Input.png').read_bytes(),src)
    if mismatch:self.assertEqual((p/'Output.png').read_bytes(),b'other existing bytes')
    else:self.assertFalse((p/'Output.png').exists())
 def test_changed_source_holds_exact_output_without_rewriting(self):
  p,s,src,out,env=self.fixture();proc=self.child(env,'crash_after_publish');self.assertEqual(proc.returncode,73,proc.stderr)
  changed=png_bytes(64,64,bytes([99,4,50])*64*64,3);(p/'Input.png').write_bytes(changed);mtime=(p/'Output.png').stat().st_mtime_ns
  proc=self.child(env,'recover');self.assertEqual(proc.returncode,0,proc.stderr);self.assertEqual(json.loads(proc.stdout)['phase'],'blocked');self.assertEqual((p/'Input.png').read_bytes(),changed);self.assertEqual((p/'Output.png').read_bytes(),out);self.assertEqual((p/'Output.png').stat().st_mtime_ns,mtime)
 def test_two_actual_sqlite_processes_cannot_claim_same_prepared_receipt(self):
  p,s,src,out,env=self.fixture();receipt.prepare(self.store(p),s);processes=[subprocess.Popen([sys.executable,'-c',CHILD,'race'],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for _ in range(2)]
  try:
   (p/'race-start').touch();codes=[]
   for proc in processes:
    stdout,stderr=proc.communicate(timeout=10);codes.append(proc.returncode);self.assertIn(proc.returncode,(0,3),stderr)
   self.assertEqual(sorted(codes),[0,3]);self.assertEqual(receipt.load(self.store(p))['phase'],'writing');self.assertFalse((p/'Output.png').exists());print('Actual SQLite multi-process claim race: exactly one writer token; no duplicate acquisition')
  finally:
   for proc in processes:
    if proc.poll() is None:proc.kill();proc.wait()
 def test_guard_cancel_scope_and_overhead(self):
  p,s,src,out,env=self.fixture();st=self.store(p);receipt.prepare(st,s);receipt.cancel(st,s);self.assertEqual(receipt.load(st)['phase'],'blocked')
  with self.assertRaises(ValueError):receipt.begin_write(st,s)
  with self.assertRaises(ValueError):receipt.verify(st,s,lambda:self.fail('blocked must not inspect'),recovery=True)
  bad={**s,'project':'d'*64};bad['spec_sha']=contract.digest({k:v for k,v in bad.items() if k!='spec_sha'})
  with self.assertRaises(ValueError):receipt.discard(st,bad)
  receipt.discard(st,s);self.assertIsNone(receipt.load(st));self.assertFalse((p/'Output.png').exists())
  with self.assertRaises(ValueError):receipt.spec('a'*64,'b'*64,'c'*64,'Input.png',s['source_sha'],'input.PNG',s['output_sha'],s['size'],32,32)
  t=[]
  for i in range(20):
   current=receipt.spec('a'*64,'b'*64,'c'*64,'Input.png',s['source_sha'],f'Out{i}.png',s['output_sha'],s['size'],32,32);expected={k:current[k] for k in receipt.OBS_FIELDS};start=time.perf_counter();receipt.prepare(st,current);receipt.begin_write(st,current);row=receipt.verify(st,current,lambda:expected);t.append(time.perf_counter()-start);self.assertEqual(row['phase'],'verified')
  print(f'20 synthetic receipt cycles, actual SQLite compare-and-swap median {sorted(t)[10]*1000:.2f}ms; receipt {len(st.load().encode())} bytes; no model')
if __name__=='__main__':unittest.main()
