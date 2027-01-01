"""Resource monitor adapted from previous exact native research Guard, unchanged sample/PSS behavior, stricter 1.5GiB cap. No model launch on import."""
import hashlib,json,os,pathlib,signal,subprocess,threading,time,argparse,sys,select
P=pathlib.Path
GIB=1024**3;RSS_CAP=int(1.5*GIB);RESERVE=GIB;PREFLIGHT=int(2.5*GIB)
ARM_SECONDS=1800;POLL=.02;MAX_GAP=.05
def digest(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024**2),b''):h.update(b)
 return h.hexdigest()
def must(x,reason):
 if not x:raise RuntimeError(reason)
def procvalue(path,key):
 for line in P(path).read_text().splitlines():
  if line.startswith(key+':'):
   a=line.split();must(len(a)>=3 and a[2]=='kB','invalid proc memory');return int(a[1])*1024
 raise RuntimeError('missing proc memory field')
def available():return procvalue('/proc/meminfo','MemAvailable')
def cgroup_dirs():
 row=[x[3:] for x in P('/proc/self/cgroup').read_text().splitlines() if x.startswith('0::')]
 must(len(row)==1,'cgroup v2 unavailable')
 root=P('/sys/fs/cgroup').resolve();path=(root/row[0].lstrip('/')).resolve()
 must(path.is_relative_to(root) and path.is_dir(),'cgroup unavailable')
 return [path,*[p for p in path.parents if p==root or p.is_relative_to(root)]]
CG=None
def headroom():
 vals=[];seen=False
 for p in CG:
  lm=p/'memory.max';cm=p/'memory.current'
  # v2 root/uncontrolled descendants need not expose memory.max. A limit
  # can exist only on an ancestor where the memory controller is active.
  if not lm.exists() and not cm.exists():continue
  if p==P('/sys/fs/cgroup') and not lm.exists():continue
  must(lm.is_file() and cm.is_file(),'incomplete cgroup memory controller')
  seen=True;lim=lm.read_text().strip();cur=int(cm.read_text())
  if lim!='max':vals.append(int(lim)-cur)
 must(seen,'cgroup memory controller unavailable')
 return min(vals) if vals else None
def process_rows():
 rows={}
 for p in P('/proc').iterdir():
  if not p.name.isdigit():continue
  try:
   s=(p/'stat').read_text().rsplit(')',1)[1].split()
   rows[int(p.name)]=(int(s[1]),int(s[2]),int(s[19]))
  except (FileNotFoundError,ProcessLookupError,PermissionError):continue
 return rows
def family(pid):
 rows=process_rows();ids={x for x,v in rows.items() if v[1]==pid or x==pid}
 while True:
  extra={x for x,v in rows.items() if v[0] in ids}
  if extra<=ids:break
  ids|=extra
 return {i:rows[i] for i in ids}
def require_pidfd():
 # Probe kernel and CPython support without signalling any other process.
 must(callable(getattr(os,'pidfd_open',None)) and callable(getattr(signal,'pidfd_send_signal',None)),'pidfd unavailable')
 fd=os.pidfd_open(os.getpid(),0)
 try:signal.pidfd_send_signal(fd,0)
 finally:os.close(fd)
class OwnedChild:
 """Only own unreaped Popen child. No numeric PID signals or group signals."""
 def __init__(self,p):
  self.p=p
  # The child has not been polled/waited; its PID cannot be reused until reaped.
  must(p.returncode is None,'child already reaped')
  self.fd=os.pidfd_open(p.pid,0)
 def exited(self,timeout_ms=0):
  poll=select.poll();poll.register(self.fd,select.POLLIN)
  events=poll.poll(timeout_ms)
  must(not events or all(e & select.POLLIN and not e & select.POLLNVAL for _,e in events),'invalid pidfd poll')
  return bool(events)
 def terminate(self):
  if self.exited():return
  try:signal.pidfd_send_signal(self.fd,signal.SIGKILL)
  except ProcessLookupError:
   must(self.exited(),'pidfd termination unconfirmed')
 def reap(self):
  must(self.exited(5000),'owned child exit unconfirmed')
  return self.p.wait(timeout=5)
 def close(self):os.close(self.fd)
class Guard:
 def __init__(self,owned,deadline):
  self.owned=owned;self.p=owned.p;self.deadline=deadline;self.done=threading.Event();self.reason=None;self.samples=0;self.peak=0;self.hwm_peak=0;self.pss_peak=0;self.pss_samples=0;self.minimum=2**63-1;self.cg_min=None;self.gap=0;self.pss_failed=False;self.unexpected_process=False;self.termination_unconfirmed=False
  self.t=threading.Thread(target=self.monitor,daemon=True);self.ps=threading.Thread(target=self.pss,daemon=True)
 def fail(self,reason):
  if self.reason is None:self.reason=reason
  self.done.set()
  try:self.owned.terminate()
  except (OSError,RuntimeError):self.termination_unconfirmed=True
 def start(self):self.t.start();self.ps.start()
 def monitor(self):
  last=None
  while not self.done.is_set():
   start=time.monotonic()
   if last is not None:
    gap=start-last;self.gap=max(self.gap,gap)
    if gap>MAX_GAP:self.fail('RSS sample gap');break
   last=start
   if start>=self.deadline:self.fail('arm deadline');break
   if self.owned.exited():return
   try:
    ids=family(self.p.pid)
    if set(ids)-{self.p.pid}:self.unexpected_process=True;self.fail('unexpected descendant/group member');break
    if self.p.pid not in ids:raise RuntimeError('owned process missing')
    ids=set(ids)|{os.getpid()};rss=sum(procvalue(f'/proc/{i}/status','VmRSS') for i in ids);hwm=sum(procvalue(f'/proc/{i}/status','VmHWM') for i in ids)
    avail=available();cg=headroom()
    self.samples+=1;self.peak=max(self.peak,rss);self.hwm_peak=max(self.hwm_peak,hwm);self.minimum=min(self.minimum,avail)
    if cg is not None:self.cg_min=cg if self.cg_min is None else min(self.cg_min,cg)
    if rss>RSS_CAP or hwm>RSS_CAP:self.fail('RSS/HWM cap');break
    if avail<RESERVE or (cg is not None and cg<RESERVE):self.fail('available reserve');break
   except (OSError,ValueError,RuntimeError,IndexError):
    if not self.owned.exited():self.fail('lost memory/process sample')
    break
   self.done.wait(max(0,POLL-(time.monotonic()-start)))
 def pss(self):
  while not self.done.is_set():
   if self.owned.exited():return
   try:
    ids=set(family(self.p.pid))
    if ids-{self.p.pid}:self.unexpected_process=True;self.fail('unexpected descendant/group member');return
    must(self.p.pid in ids,'owned process missing');ids.add(os.getpid())
    total=sum(procvalue(f'/proc/{i}/smaps_rollup','Pss') for i in ids)
    self.pss_peak=max(self.pss_peak,total);self.pss_samples+=1
   except (OSError,ValueError,RuntimeError,IndexError):
    if not self.owned.exited():self.pss_failed=True;self.fail('lost PSS sample')
    return
   self.done.wait(.25)
 def check(self):must(self.reason is None and not self.owned.exited(),'guard/server: '+str(self.reason or 'exited'))
 def finish(self):
  self.done.set();self.t.join(2);self.ps.join(2);must(not self.t.is_alive() and not self.ps.is_alive(),'monitor not reaped')
  return dict(samples=self.samples,aggregate_rss_peak_bytes=self.peak,conservative_sum_hwm_peak_bytes=self.hwm_peak,sampled_aggregate_pss_peak_bytes=self.pss_peak,pss_samples=self.pss_samples,memavailable_min_bytes=self.minimum if self.samples else None,cgroup_headroom_min_bytes=self.cg_min,max_sample_gap_ms=self.gap*1000,guard_failure=self.reason,unexpected_process_observed=self.unexpected_process,termination_unconfirmed=self.termination_unconfirmed)

def main():
 global CG
 p=argparse.ArgumentParser()
 for n in ('lock','graph','tokenizer','train_blind','train_gold','calibration_blind','calibration_gold','final_blind','ood_blind','output','guard_output'):p.add_argument('--'+n.replace('_','-'),required=True)
 a=p.parse_args();must(os.environ.get('BOB_ENCODER071_RESEARCH_ONLY')=='ROOT_REVIEWED_LOCAL_DISCRIMINATIVE_STUDY','no reviewed execution');out=P(a.output).resolve();proof=P(a.guard_output).resolve();must(not out.exists() and not proof.exists() and proof.parent==out.parent,'dedicated output')
 expected_graph='783fea82d71a58179b830a4dbd2d58447e640609e98eedf9ffa12622d375a672';expected_tok='2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8'
 must(P(a.graph).stat().st_size==118412398 and filehash(a.graph)==expected_graph and P(a.tokenizer).stat().st_size==9081518 and filehash(a.tokenizer)==expected_tok,'asset identity')
 require_pidfd()
 CG=cgroup_dirs();cg=headroom();cpu=sorted(os.sched_getaffinity(0));must(available()>=PREFLIGHT and (cg is None or cg>=PREFLIGHT) and len(cpu)>=4,'resource preflight')
 for x in P('/proc').iterdir():
  if x.name.isdigit():
   try:must((x/'comm').read_text().strip()!='llama-server','another native model active')
   except (FileNotFoundError,ProcessLookupError):pass
 # Child receives only exact role-specific paths, never final or OOD gold.
 cmd=['taskset','-c',','.join(map(str,cpu[:4])),sys.executable,str(P(__file__).with_name('run_study.py'))]
 for n in vars(a):
  if n!='guard_output':cmd+=['--'+n.replace('_','-'),str(P(getattr(a,n)).resolve())]
 env={k:v for k,v in os.environ.items() if not k.startswith(('HF_','HUGGINGFACE_','ORT_')) and k not in ('HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','http_proxy','https_proxy','all_proxy')};env.update(OMP_NUM_THREADS='4',OPENBLAS_NUM_THREADS='4',MKL_NUM_THREADS='4',NUMEXPR_NUM_THREADS='4',PYTHONDONTWRITEBYTECODE='1')
 start=time.monotonic();proc=None;owned=None;guard=None;interrupted=False;joined=False
 result={'status':'HOLD','lock_sha256':filehash(a.lock),'graph_sha256':expected_graph,'tokenizer_sha256':expected_tok,'artifacts':{},'authority':False,'cleanup_method':'owned_pidfd','reaped_group':False,'owned_child_reaped':False,'cleanup_unconfirmed':True}
 def interrupted_handler(sig,frame):
  nonlocal interrupted
  interrupted=True
 previous={sig:signal.signal(sig,interrupted_handler) for sig in (signal.SIGTERM,signal.SIGINT)}
 try:
  with proof.with_suffix('.worker.log').open('xb') as log:
   must(not interrupted,'interrupted before launch')
   proc=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True)
   owned=OwnedChild(proc);guard=Guard(owned,start+ARM_SECONDS);guard.start()
   while not owned.exited(100):
    if interrupted:guard.fail('external interruption');break
    if time.monotonic()>=start+ARM_SECONDS:guard.fail('arm deadline');break
 except (OSError,RuntimeError,subprocess.TimeoutExpired) as e:result['error']=type(e).__name__
 finally:
  if owned:
   try:
    if interrupted and guard:guard.fail('external interruption')
    if not owned.exited():owned.terminate()
    if guard:
     result['memory']=guard.finish();joined=True
    # Observe while PID is still exclusively owned/unreaped. Never signal
    # any descendant or group member, even if numeric identity seems known.
    if owned.exited(5000):
     remaining=family(proc.pid)
     unexpected=bool(set(remaining)-{proc.pid}) or bool(guard and guard.unexpected_process)
     result['unexpected_process_observed']=unexpected
     result['exit_code']=owned.reap();result['owned_child_reaped']=True
     result['reaped_group']=proc.pid in remaining and not unexpected and joined and not guard.termination_unconfirmed
     result['cleanup_unconfirmed']=not result['reaped_group']
   except (OSError,RuntimeError,subprocess.TimeoutExpired) as e:result['error']='owned cleanup '+type(e).__name__
   finally:
    if joined or guard is None:owned.close()
  # If pidfd acquisition after spawn fails, do not poll/reap/signal by PID.
  # Dedicated disposable runner must be discarded; mark cleanup unconfirmed.
  for sig,handler in previous.items():signal.signal(sig,handler)
  for n in ('fit-receipt.json','semantic-head.json','calibration-proof.json','final-predictions.json','ood-predictions.json','timings.json'):
   if (out/n).is_file():result['artifacts'][n]=filehash(out/n)
  m=result.get('memory',{});result['elapsed_ms']=(time.monotonic()-start)*1000
  if not interrupted and 'error' not in result and result.get('exit_code')==0 and result.get('reaped_group') is True and len(result['artifacts'])==6 and m.get('samples',0)>0 and m.get('pss_samples',0)>0 and m.get('guard_failure') is None:result['status']='COMPLETE_MEASUREMENT'
  proof.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
 print(result['status'],result.get('memory',{}).get('guard_failure'));return 0 if result['status']=='COMPLETE_MEASUREMENT' else 1
if __name__=='__main__':raise SystemExit(main())
