"""Actual synthetic offline Java/Python challenge parity, no Android runtime claimed."""
import os,tempfile,subprocess,json,hashlib
from pathlib import Path
import goal_contract068 as c,controller070 as d,textdiff053,live_goal070,bridge070
from auth070 import Auth
from fixtures070 import state
HERE=Path(__file__).parent.resolve()
def write(p,x):p.write_text(c.canonical(x),encoding='utf-8')
def setup(w):
 r=w/'project';r.mkdir();orig={'Stary.txt':b'alpha\nbeta\n','Nowy.txt':b'alpha\ngamma\n'}
 for n,b in orig.items():(r/n).write_bytes(b)
 k=os.urandom(96);fd=os.open(w/'host-keys',os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
 with os.fdopen(fd,'wb') as f:f.write(k)
 steps=[{'id':'s1','tool':'text_hash','args':{'path':'Stary.txt'},'effect':'local_read'},{'id':'s2','tool':'text_hash','args':{'path':'Nowy.txt'},'effect':'local_read'},{'id':'s3','tool':'text_diff_receipt','args':{'paths':list(orig),'source_ids':['s1','s2']},'effect':'local_read'}]
 def array(s):return {'type':'array','items':s,'minItems':2,'maxItems':2}
 metas=[d.metadata('text_hash','Exact local text hash',d.obj({'path':d.string(160)}),retry_exact=True),d.metadata('text_diff_receipt','Actual local comparison',d.obj({'paths':array(d.string(160)),'source_ids':array(d.string(48))}),verifier='typed_observation',prerequisites=2)]
 reg={m['id']:d.Tool(m,lambda s:s in steps,lambda *_:None,lambda *_:False,lambda *_:False) for m in metas}
 h=lambda b:hashlib.sha256(b).hexdigest()
 base=c.build(h('Pokaż różnice tekstowe plików Stary.txt i Nowy.txt'.encode()),h(str(r.resolve()).encode()),steps)
 p=d.build(base,{'s1':[],'s2':[],'s3':['s1','s2']},reg)
 assert d.valid_plan(p,reg,p)
 write(w/'plan.json',p);write(w/'catalog.json',d.catalog(reg))
 bm=json.loads((HERE.parent/'correction-advisory070-HOLD/advisory-benchmark.json').read_text())
 a=next(x for x in bm['cases'] if x['expected']!='cancel' and x['role']=='cancel')
 write(w/'real-advisory.json',{'text':a['text'],'role':a['role'],'confidence_milli':round(a['confidence']*1000),'margin_milli':round(a['margin']*1000)})
 return r,orig,k
def java(w,mode,*args,rc=0):
 p=subprocess.run(['java','-cp',str(HERE/'classes'),'pl.localagent.ai.TestChallenge070',mode,str(w),*args],capture_output=True,text=True,timeout=30)
 assert p.returncode==rc,(mode,p.returncode,p.stdout,p.stderr)
 return [(a,json.loads(b)) for a,b in (x.split(' ',1) for x in p.stdout.splitlines())],p.stderr
def row(w):return json.loads((w/'interaction.json').read_text())
def init(w):
 r,orig,k=setup(w);ev,_=java(w,'init');active=dict(ev)['ACTIVE']
 assert Auth(k[32:64],live_goal070.DOMAIN).open(row(w)['live'])==active
 assert live_goal070.valid(active)
 ck=Auth(k[:32]).open((w/'checkpoint.json').read_text())
 assert len(ck['steps'])==3 and all(s['status']=='verified' for s in ck['steps'])
 assert active['receipt']['report']==textdiff053.report(*(v.decode() for v in orig.values()))
 assert active['receipt']['source_sha']==[hashlib.sha256(v).hexdigest() for v in orig.values()]
 write(w/'old.json',active)
 return r,orig,k,active
def choose_flow(w,k,active):
 ev,_=java(w,'flow');ev=dict(ev)
 assert 'FALSE_CANCEL_CHOICE'in ev and ev['CHOICE']['epoch']==3
 pair=row(w);assert Auth(k[32:64],live_goal070.DOMAIN).open(pair['live'])==active
 ch=Auth(k[64:],bridge070.DOMAIN).open(pair['challenge'])
 assert bridge070.valid_challenge(ch) and ch['id']==ev['CHOICE']['id']
 return ch,pair
def original(r,orig):assert {p.name:p.read_bytes() for p in r.iterdir()}==orig
def normal():
 with tempfile.TemporaryDirectory() as td:
  w=Path(td);r,orig,k,active=init(w);ch,pair=choose_flow(w,k,active)
  st,mem=state(r)
  lv=live_goal070.Live(st.chat,Auth(k[32:64],live_goal070.DOMAIN))
  assert lv.store.cas(None,pair['live'])
  auth=Auth(k[64:],bridge070.DOMAIN)
  assert d.Store(st.chat,auth,bridge070.KEY).cas(None,pair['challenge'])
  py=bridge070.Bridge(lv,auth,Auth(os.urandom(32),b'host-correction070-test\0'),None,now=lambda:1000).choose(ch['id'],'cancel_output','control1')
  mem.db.close()
  ev,_=java(w,'choose',ch['id']);j=dict(ev)['RESULT']
  assert j['kind']==py['kind']=='cancelled' and j['text']==py['text'] and 'gamma' in j['text']
  assert {x:v for x,v in j['ticket'].items() if x!='incarnation'}=={x:v for x,v in py['ticket'].items() if x!='incarnation'}
  final=Auth(k[32:64],live_goal070.DOMAIN).open(row(w)['live']);assert live_goal070.valid(final) and final['pending'] is None
  assert dict(java(w,'stale',ch['id'])[0])['STALE']['held']
  original(r,orig);print('PASS Java actual read-only 3-step comparison, measured false-cancel advisory held, restart choice, Python signed-state parity, stale callback rejected')
def direct():
 with tempfile.TemporaryDirectory() as td:
  w=Path(td);r,orig,k,active=init(w);ev,_=java(w,'direct');assert dict(ev)['DIRECT']['kind']=='cancelled';original(r,orig);print('PASS direct cancel supersedes inflight advice, no duplicate prompt')
def drift():
 with tempfile.TemporaryDirectory() as td:
  w=Path(td);r,orig,k,active=init(w);ch,_=choose_flow(w,k,active);(r/'Nowy.txt').write_bytes(b'changed\n')
  ev,_=java(w,'choose',ch['id']);j=dict(ev)['RESULT'];assert 'nie jest aktualne' in j['text'] and 'gamma' not in j['text']
  original(r,{**orig,'Nowy.txt':b'changed\n'});print('PASS source drift holds old comparison, no output')
def tamper():
 with tempfile.TemporaryDirectory() as td:
  w=Path(td);r,orig,k,active=init(w);ch,pair=choose_flow(w,k,active)
  env=json.loads(pair['challenge']);env['payload']['ingress_id']='forged';pair['challenge']=c.canonical(env);write(w/'interaction.json',pair)
  raw=(w/'interaction.json').read_bytes();ev,err=java(w,'choose',ch['id'],rc=1)
  assert not ev and 'unauthenticated checkpoint' in err and (w/'interaction.json').read_bytes()==raw
  original(r,orig);print('PASS tampered challenge fails before active change')
if __name__=='__main__':normal();direct();drift();tamper()
