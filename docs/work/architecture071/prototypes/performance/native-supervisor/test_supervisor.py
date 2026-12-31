"""Actual Linux subprocess proof; all signals through exact Popen owners."""
import ctypes,os,re,select,signal,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).parent.resolve()
SUP=ROOT/'owned_supervisor'
WORKER=ROOT/'bob_qa_worker'
def alive(pid):
 try:
  r=Path(f'/proc/{pid}/stat').read_text();return r[r.rfind(')')+2:].split()[0]!='Z'
 except FileNotFoundError:return False
def ident(pid):
 s=Path(f'/proc/{pid}/stat').read_text();a=s[s.rfind(')')+2:].split()
 return int(a[1]),int(a[19])
def readlines(stream,until,limit=5):
 end=time.monotonic()+limit;text=[]
 while time.monotonic()<end:
  # raw unbuffered pipe; no readline ambiguity.
  if not select.select([stream],[],[],max(0,end-time.monotonic()))[0]:break
  line=stream.readline()
  if not line:break
  text.append(line.decode().strip())
  if any(until in x for x in text):return text
 raise AssertionError((until,text))
def start(mode):
 p=subprocess.Popen([str(SUP),mode],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,bufsize=0)
 lines=readlines(p.stdout,'WORKER_READY')
 m=re.search(r'SUPERVISOR parent=(\d+) self=(\d+) child=(\d+)','\n'.join(lines))
 # Child/supervisor stdout ordering can race; read supervisor line if needed.
 if not m:
  lines+=readlines(p.stdout,'SUPERVISOR');m=re.search(r'SUPERVISOR parent=(\d+) self=(\d+) child=(\d+)','\n'.join(lines))
 assert m
 parent,owner,child=map(int,m.groups());assert parent==os.getpid() and owner==p.pid and child!=owner
 pp,ticks=ident(child);assert pp==owner and alive(child)
 print('START',mode,'parent',parent,'owner',owner,'child',child,'ticks',ticks)
 return p,child
def close(p,child,how,expect_force):
 t=time.monotonic()
 if how=='eof':p.stdin.close()
 else:p.terminate()
 assert p.wait(timeout=4)==0
 if not p.stdin.closed:p.stdin.close()
 content=p.stdout.read().decode();p.stdout.close()
 assert ('KILL_OWNED' in content)==expect_force and 'REAPED child='+str(child) in content and not alive(child),content
 print('CLOSE',how,'force',expect_force,'elapsed_ms',round((time.monotonic()-t)*1000),content.replace('\n',' | '))
def cleanup(p):
 if p.poll() is None:p.terminate()
 if not p.stdin.closed:p.stdin.close()
 try:p.wait(timeout=5)
 except subprocess.TimeoutExpired:p.kill();p.wait(timeout=3)
 if not p.stdout.closed:p.stdout.close()
# Actual independent peer and normal/TERM-resistant worker, no numeric kill.
a,old=start('stubborn');b,peer=start('normal')
try:
 close(a,old,'term',True);assert alive(peer) and b.poll() is None
 close(b,peer,'eof',False)
finally:cleanup(a);cleanup(b)
c,child=start('stubborn')
try:close(c,child,'eof',True)
finally:cleanup(c)
# Parent-death gate. Subreaper only in isolated test driver so supervisor
# gets reaped after surrogate parent's abrupt exit. No PID signal by number.
libc=ctypes.CDLL(None,use_errno=True);assert libc.prctl(36,1,0,0,0)==0 # PR_SET_CHILD_SUBREAPER
script='''import subprocess,sys,os,time
p=subprocess.Popen([sys.argv[1],"stubborn"],stdin=subprocess.PIPE)
time.sleep(.12)
os._exit(0)
'''
p=subprocess.Popen([sys.executable,'-c',script,str(SUP)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,bufsize=0)
try:
 assert p.wait(timeout=3)==0
 lines=readlines(p.stdout,'REAPED',5);print('PARENT_DEATH',lines)
 m=re.search(r'SUPERVISOR parent=(\d+) self=(\d+) child=(\d+)','\n'.join(lines));assert m and int(m[1])==p.pid
 sup,ch=int(m[2]),int(m[3]);assert 'KILL_OWNED' in '\n'.join(lines) and not alive(ch)
 # Actual adopted supervisor is a direct child now, no signal.
 end=time.monotonic()+3
 while time.monotonic()<end:
  got,status=os.waitpid(sup,os.WNOHANG)
  if got:assert os.waitstatus_to_exitcode(status)==0;break
  time.sleep(.02)
 else:raise AssertionError('adopted supervisor not reaped')
finally:p.stdout.close()
# Supervisor hard death: child PDEATHSIG kill, test subreaper confirms exit
# without PID signaling the worker. Unlike orderly path, not supervisor reap.
q,ch=start('stubborn')
try:
 q.kill();assert q.wait(timeout=3)<0
 end=time.monotonic()+3
 while time.monotonic()<end:
  got,status=os.waitpid(ch,os.WNOHANG)
  if got:
   assert os.WIFSIGNALED(status) and os.WTERMSIG(status)==signal.SIGKILL;break
  time.sleep(.02)
 else:raise AssertionError('orphan worker not killed by PDEATHSIG')
 assert not alive(ch);print('SUPERVISOR_HARD_DEATH worker SIGKILL verified and adopted by test subreaper')
finally:cleanup(q)
# Surrogate owner closes both private pipes on abrupt death; supervisor ignores
# SIGPIPE and still reaps exact worker. Outer test receives only identity proof
# from the surrogate before exit, not the wrapper's now-unreadable receipt.
script2="""import subprocess,sys,os
p=subprocess.Popen([sys.argv[1],"stubborn"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,bufsize=0)
a=p.stdout.readline();b=p.stdout.readline();os.write(1,a+b);os._exit(0)
"""
p=subprocess.Popen([sys.executable,'-c',script2,str(SUP)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,bufsize=0)
try:
 assert p.wait(timeout=3)==0
 lines=p.stdout.read().decode();m=re.search(r'SUPERVISOR parent=(\d+) self=(\d+) child=(\d+)',lines);assert m and int(m[1])==p.pid
 sup,ch=int(m[2]),int(m[3]);end=time.monotonic()+3
 while time.monotonic()<end:
  got,status=os.waitpid(sup,os.WNOHANG)
  if got:assert os.waitstatus_to_exitcode(status)==0;break
  time.sleep(.02)
 else:raise AssertionError('pipe-closed adopted supervisor not reaped')
 assert not alive(ch);print('PARENT_DEATH_PRIVATE_PIPES supervisor exit0, original child gone')
finally:p.stdout.close()
# New fixed synthetic supervisor self-death enum used by actual Android gate.
q,ch=start('qa-self-crash')
try:
 assert q.wait(timeout=5)==-signal.SIGKILL
 log=q.stdout.read().decode();assert 'QA_SELF_CRASH self='+str(q.pid) in log and 'REAPED child=' not in log
 end=time.monotonic()+3
 while time.monotonic()<end:
  got,status=os.waitpid(ch,os.WNOHANG)
  if got:assert os.WIFSIGNALED(status) and os.WTERMSIG(status)==signal.SIGKILL;break
  time.sleep(.02)
 else:raise AssertionError('synthetic self-crash child not killed')
 print('SUPERVISOR_QA_SELF_CRASH exact child PDEATHSIG confirmed')
finally:cleanup(q)
assert subprocess.run([str(SUP),'arbitrary'],stdin=subprocess.PIPE,capture_output=True,timeout=2).returncode==64
assert subprocess.run([str(SUP),'normal'],stdin=subprocess.DEVNULL,capture_output=True,timeout=2).returncode==65
print('PASS actual Linux fixed owned-child supervisor: normal, TERM-resistant, EOF, parent crash, supervisor hard death, distinct peer, invalid input held. Android native untested.')
