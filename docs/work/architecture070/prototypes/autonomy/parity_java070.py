"""Rebuilt actual JVM/Python six-step proof on recovered exact source."""
import os,tempfile,subprocess,json
from pathlib import Path
import goal_contract068 as c
from auth070 import Auth
import controller070 as d,providers070 as p
from fixtures070 import *
HERE=Path(__file__).parent.resolve()
def init(work,broken=False):
    root=work/'project';root.mkdir();f=setup(root,broken);key=os.urandom(32)
    fd=os.open(work/'host-key',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'wb') as h:h.write(key)
    return root,f,Auth(key)
def java(work,mode,rc=0):
    proc=subprocess.run(['java','-cp',str(HERE/'classes'),'pl.localagent.ai.TestRunner070',mode,str(work)],capture_output=True,text=True,timeout=40)
    assert proc.returncode==rc,(mode,proc.returncode,proc.stdout,proc.stderr)
    events=[json.loads(x[6:]) for x in proc.stdout.splitlines() if x.startswith('EVENT ')]
    rows=[json.loads(x[7:]) for x in proc.stdout.splitlines() if x.startswith('RESULT ')]
    return rows[-1] if rows else None,events,proc.stderr
def plan(work,st,mutate=lambda s:None):
    q,r=p.prepare(st.chat,READ,CRIT,mutate)
    (work/'plan.json').write_text(c.canonical(q),encoding='utf-8');(work/'catalog.json').write_text(c.canonical(d.catalog(r)),encoding='utf-8')
    return q,r
def same(py,jv):
    if py!=jv:
      for x,y in zip(py['steps'],jv['steps']):
       if x!=y:print('DIFF',x,y,flush=True)
    assert py==jv
def normal(mode,broken=False):
    with tempfile.TemporaryDirectory() as td:
      work=Path(td);root,orig,auth=init(work,broken);st,mem=state(root);count=0
      def mutate(s):
       nonlocal count
       if mode in ('retry','retry-limit') and s['tool']=='csvstructure' and count<(1 if mode=='retry' else 2):
        count+=1
        with (root/'Tabela.csv').open('ab') as f:f.write(f'R{count},9\n'.encode())
      q,r=plan(work,st,mutate);py=d.run(q,r,d.Store(st.chat,auth),expected=q)
      for n,b in orig.items():(root/n).write_bytes(b)
      jv,events,_=java(work,mode);same(py,jv);assert auth.open((work/'checkpoint.json').read_text())==jv
      changed=orig['Tabela.csv']+(b'R1,9\n' if mode in ('retry','retry-limit') else b'')+(b'R2,9\n' if mode=='retry-limit' else b'')
      assert {n:(root/n).read_bytes() for n in orig}=={**orig,'Tabela.csv':changed}
      print('PASS actual full receipt parity',mode,('broken WAV' if broken else ''),[x['status'] for x in jv['steps']],[x['attempts'] for x in jv['steps']],flush=True);mem.db.close()
def interrupted(mode):
    with tempfile.TemporaryDirectory() as td:
      work=Path(td);root,orig,auth=init(work);st,mem=state(root);q,r=plan(work,st)
      row,events,_=java(work,mode,73 if mode=='crash' else 0);raw=(work/'checkpoint.json').read_text();old=d.read_state(raw,q,r,auth)
      if mode=='crash':assert old['steps'][3]['status']=='running' and old['steps'][3]['attempts']==1
      else:assert row==old and old['phase']=='paused'
      if mode=='cancel':
       env=json.loads(raw);rec=env['payload']['steps'][0];rr=rec['result'];rr['message']=rr['message'].replace('8000','9000');rr['evidence']['report_sha']=c.digest(rr['message']);rec['sha']=c.digest(rr);forged=c.canonical(env);(work/'checkpoint.json').write_text(forged)
       result,ev,err=java(work,'resume',1);assert result is None and not ev and 'unauthenticated checkpoint' in err and (work/'checkpoint.json').read_text()==forged
       (work/'checkpoint.json').write_text(raw)
      (root/'Mono.wav').write_bytes(b'changed after earlier actual observation')
      store=d.Store(st.chat,auth);assert store.cas(None,raw);py=d.run(q,r,store,expected=q,resume=True)
      jv,events,_=java(work,'resume');same(py,jv)
      started=[e['id'] for e in events if e['event']=='started'];wanted=['s4','s5','s6'] if mode=='crash' else ['s3','s4','s5','s6'] if mode=='cancel' else ['s2','s3','s4','s5','s6']
      assert started==wanted and jv['steps'][0]==old['steps'][0] and jv['steps'][3]['result']['evidence']['criterion_met'] is True
      replay,ev,_=java(work,'resume');assert replay==jv and not ev
      print('PASS JVM actual',mode,'restart; Python same checkpoint identical; unfinished only',started,flush=True);mem.db.close()
def denied():
    with tempfile.TemporaryDirectory() as td:
      work=Path(td);root,orig,auth=init(work);st,mem=state(root);plan(work,st);r,ev,err=java(work,'forged',1);assert r is None and not ev and 'unapproved plan' in err and not (work/'checkpoint.json').exists();mem.db.close();print('PASS invented source held before dispatch',flush=True)
if __name__=='__main__':
    normal('normal');normal('normal',True);normal('retry');normal('retry-limit');interrupted('cancel');interrupted('deadline');interrupted('crash');denied()
