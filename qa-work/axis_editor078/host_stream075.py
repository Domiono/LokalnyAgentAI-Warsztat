"""QA-only bounded continuous logcat capture. Product HOST tags unchanged."""
import hashlib,json,re,secrets,subprocess,threading,time
from pathlib import Path
LINE=re.compile(rb'^\s*(\d+\.\d+)\s+(\d+)\s+(\d+)\s+([VDIWEF])\s+([^:]+):\s*(.*?)\s*$')
HOST=re.compile(rb'HOST_[A-Za-z0-9_]{1,110}')
BOUNDARY=re.compile(rb'Q074_[a-f0-9]{12}_[0-9]{4}')
class Capture:
 MAX_BYTES=8*1024*1024;MAX_RECORDS=2000
 def __init__(self):
  self.records=[];self.digest=hashlib.sha256();self.raw_bytes=0;self.fatal=False;self.error=None;self.eof=False;self.closing=False;self.lock=threading.Lock()
 def feed(self,line):
  with self.lock:
   self.raw_bytes+=len(line);self.digest.update(line)
   if self.raw_bytes>self.MAX_BYTES or len(line)>65536:raise AssertionError('bounded logcat stream size exceeded')
   if b'FATAL EXCEPTION' in line:self.fatal=True
   m=LINE.fullmatch(line.rstrip(b'\r\n'))
   if not m:
    if re.search(rb'BobGeometry(?:070|QA074)\s*:',line):raise AssertionError('unparsed scoped logcat record')
    return
   ts,pid,tid,level,tag,msg=m.groups();tag=tag.strip()
   if tag==b'BobGeometry070':assert HOST.fullmatch(msg),'nonfixed product HOST message'
   elif tag==b'BobGeometryQA074':assert BOUNDARY.fullmatch(msg),'nonfixed QA marker'
   else:return
   if len(self.records)>=self.MAX_RECORDS:raise AssertionError('bounded scoped record count exceeded')
   self.records.append({'seq':len(self.records)+1,'epoch':ts.decode('ascii'),'pid':int(pid),'tid':int(tid),'tag':tag.decode('ascii'),'message':msg.decode('ascii')})
 def snapshot(self):
  with self.lock:
   return {'records':list(self.records),'raw_sha256':self.digest.hexdigest(),'raw_bytes':self.raw_bytes,'fatal_exception':self.fatal,'error':self.error,'eof':self.eof}
 def check(self):
  s=self.snapshot();assert not s['fatal_exception'] and not s['error'] and (not s['eof'] or self.closing),s['error'] or 'unexpected native logcat exit or fatal exception'
  return s
class Stream:
 def __init__(self,adb,out):
  self.adb=adb;self.out=Path(out);self.cap=Capture();self.token=secrets.token_hex(6);self.counter=0;self.phases=[]
  assert adb('get-serialno').strip()==b'emulator-5554'
  self.proc=subprocess.Popen(['adb','-s','emulator-5554','logcat','-v','epoch','-s','BobGeometry070:I','BobGeometryQA074:I','AndroidRuntime:E'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  self.worker=threading.Thread(target=self._read,daemon=True);self.worker.start()
 def _read(self):
  try:
   while True:
    line=self.proc.stdout.readline(65537)
    if not line:break
    self.cap.feed(line)
  except BaseException as e:
   with self.cap.lock:self.cap.error=type(e).__name__+': '+str(e)[:180]
  finally:
   with self.cap.lock:self.cap.eof=True
 def save(self):
  evidence=self.cap.snapshot();evidence['phases']=list(self.phases);self.out.write_text(json.dumps(evidence,indent=2,sort_keys=True)+'\n')
 def boundary(self):
  self.cap.check();self.counter+=1;assert self.counter<1000
  marker=f'Q074_{self.token}_{self.counter:04d}'
  # QA-only shell marker: separate tag, does not alter/instrument app or count as HOST work.
  self.adb('shell','log','-p','i','-t','BobGeometryQA074',marker,timeout=15)
  until=time.monotonic()+15
  while time.monotonic()<until:
   s=self.cap.check();hits=[r for r in s['records']if r['tag']=='BobGeometryQA074'and r['message']==marker]
   assert len(hits)<=1,'duplicate boundary'
   if hits:self.save();return hits[0]
   time.sleep(.05)
  self.save();raise AssertionError('actual logcat boundary not observed')
 def begin(self,label):
  assert not any(p['label']==label for p in self.phases)
  return label,self.boundary()
 def end(self,begin,verified=0,held=0):
  label,start=begin;end=self.boundary();records=self.cap.check()['records']
  phase=check_phase(records,start,end,verified,held);phase['label']=label;self.phases.append(phase);self.save();return phase
 def finish(self):
  # All product records must belong to exactly one recorded phase, not hidden between actions.
  end=self.boundary();s=self.cap.check();all_hosts=[r['seq']for r in s['records']if r['tag']=='BobGeometry070']
  seen=[seq for p in self.phases for seq in p['host_seqs']]
  assert all_hosts==seen,'unscoped or missing HOST records'
  assert sum(p['verified']for p in self.phases)==3+1 and sum(p['held']for p in self.phases)==0
  self.save()
 def close(self):
  self.cap.closing=True
  if self.proc.poll() is None:self.proc.terminate()
  try:self.proc.wait(timeout=10)
  except subprocess.TimeoutExpired:self.proc.kill();self.proc.wait(timeout=5)
  self.worker.join(timeout=10);assert not self.worker.is_alive(),'owned logcat reader not reaped'
  self.proc.stdout.close();self.save()
def check_phase(records,start,end,verified,held):
 from decimal import Decimal
 assert start['tag']==end['tag']=='BobGeometryQA074'and start['seq']<end['seq']
 assert Decimal(start['epoch'])<=Decimal(end['epoch'])
 hosts=[r for r in records if start['seq']<r['seq']<end['seq']and r['tag']=='BobGeometry070']
 assert all(Decimal(start['epoch'])<=Decimal(r['epoch'])<=Decimal(end['epoch'])for r in hosts),'HOST timestamp outside actual QA action boundaries'
 messages=[r['message']for r in hosts]
 assert messages.count('HOST_receipt_hash_verified')==verified+held
 assert messages.count('HOST_semantic_verified')==verified and messages.count('HOST_semantic_held')==held
 assert messages.count('HOST_cleanup_done')==verified+held
 if not (verified or held):assert not hosts,'unexpected actual worker activity'
 else:
  # No partial extra worker sequence can hide between exact receipts/cleanup.
  assert messages.count('HOST_page_origin_ok')==verified+held and messages.count('HOST_BOBGEOM070_worker_constructed')==verified+held
  assert messages[-1]=='HOST_cleanup_done'
 return {'start':start,'end':end,'host_seqs':[r['seq']for r in hosts],'verified':verified,'held':held,'receipt_count':verified+held,'cleanup_count':verified+held}
