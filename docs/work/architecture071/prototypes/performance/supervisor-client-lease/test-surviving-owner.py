"""Linux actual owner stays alive while separate client self exits; no PID signaling.
Not Binder/native Android proof. Native supervisor C source exact old bytes.
"""
import os,re,sys,subprocess,tempfile,pathlib,time,select
ROOT=pathlib.Path(__file__).parent
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td);sup=p/'owned_supervisor';worker=p/'bob_qa_worker'
 for src,out in ((ROOT/'supervisor.c',sup),(ROOT/'worker.c',worker)):subprocess.run(['cc','-O2','-Wall','-Wextra','-Werror',str(src),'-o',str(out)],check=True)
 def ident(pid):
  try:
   s=pathlib.Path(f'/proc/{pid}/stat').read_text();f=s[s.rfind(')')+2:].split();return int(f[1]),int(f[19]),f[0]
  except FileNotFoundError:return None
 def start(mode):
  v=subprocess.Popen([str(sup),mode],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,bufsize=0);raw=[];end=time.monotonic()+3
  while time.monotonic()<end:
   if not select.select([v.stdout],[],[],max(0,end-time.monotonic()))[0]:break
   b=v.stdout.readline();raw.append(b.decode());s=''.join(raw)
   if 'SUPERVISOR parent='in s and 'WORKER_READY'in s:break
  m=re.search(r'SUPERVISOR parent=(\d+) self=(\d+) child=(\d+)',s);assert m and int(m[1])==os.getpid() and int(m[2])==v.pid
  child=int(m[3]);identity=ident(child);assert identity and identity[0]==v.pid and identity[2]!='Z';return v,child,identity
 def exactgone(pid,old):
  n=ident(pid);return n is None or n[:2]!=old[:2]
 def cleanup(v):
  if v.poll() is None:
   if not v.stdin.closed:v.stdin.close()
   try:v.wait(timeout=4)
   except subprocess.TimeoutExpired:v.terminate();v.wait(timeout=4)
  if not v.stdin.closed:v.stdin.close()
  v.stdout.close()
 # Fixed client only self-exits after explicit pipe cue, no worker or PID knowledge.
 client=subprocess.Popen([sys.executable,'-c','import os,sys; print("CLIENT_READY",flush=True); sys.stdin.buffer.read(1); os._exit(0)'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0)
 a=b=None
 try:
  assert select.select([client.stdout],[],[],3)[0] and client.stdout.readline().strip()==b'CLIENT_READY';ci=ident(client.pid);assert ci and ci[0]==os.getpid()
  a,ch,old=start('stubborn');b,peer,peerid=start('normal');owner=ident(os.getpid());t=time.monotonic()
  hwm=sum(int(re.search(r"(?m)^VmHWM:\s+(\d+)",pathlib.Path(f"/proc/{pid}/status").read_text())[1]) for pid in (os.getpid(),client.pid,a.pid,ch,b.pid,peer));print("synthetic aggregate observed VmHWM KiB",hwm)
  client.stdin.write(b'x');client.stdin.close();assert client.wait(timeout=3)==0 and exactgone(client.pid,ci)
  # Surviving owner now closes only its exact captured wrapper's control pipe.
  a.stdin.close();assert a.wait(timeout=4)==0;log=a.stdout.read().decode();assert 'TERM_OWNED child='+str(ch)+'\n' in log and 'KILL_OWNED child='+str(ch)+'\n' in log and f'REAPED child={ch} phase=2 exit=-1 signal=9\n' in log and exactgone(ch,old)
  assert ident(os.getpid())[:2]==owner[:2] and b.poll() is None and ident(peer)[:2]==peerid[:2]
  print('PASS actual Linux client self-exit; surviving owner exact stubborn waitpid receipt, separate normal peer unchanged; elapsed_ms',round((time.monotonic()-t)*1000))
  b.stdin.close();assert b.wait(timeout=4)==0;log=b.stdout.read().decode();assert f'REAPED child={peer} phase=1 exit=-1 signal=15\n' in log and exactgone(peer,peerid)
  print('PASS peer normal cleanup after independent receipt; all direct subprocess handles reaped; no numeric signal inputs')
 finally:
  if client.poll() is None:client.terminate();client.wait(timeout=3)
  if not client.stdin.closed:client.stdin.close()
  client.stdout.close();client.stderr.close()
  for v in (a,b):
   if v is not None:cleanup(v)
