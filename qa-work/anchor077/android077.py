"""Actual API35 chat UI, scoped synthetic only; no visual renderer or inference."""
import json,os,sys,time,re,subprocess,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn
from android_input065 import send_exact
import fixture077 as F
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').strip()==b'emulator-5554'
pkg='pl.localagent.ai.bob';C=F.C;out=Path('result').resolve();trace=out/'anchor077-trace.txt';log=out/'anchor077-server.log'
def journal(initial=False):
 if initial:
  def check(*a):return subprocess.run(['adb','shell','run-as',pkg,*a],capture_output=True,timeout=40)
  private=check('test','-d','.');assert private.returncode==0 and not private.stdout and not private.stderr
  missing=[]
  for name in ('shared_prefs/private_agent.xml','shared_prefs/private_agent.xml.bak'):
   exists=check('test','-e',name);assert exists.returncode in (0,1) and not exists.stdout and not exists.stderr
   missing.append(exists.returncode==1)
  if all(missing):return []
 raw=adb('exec-out','run-as',pkg,'cat','shared_prefs/private_agent.xml');root=ET.fromstring(raw);assert root.tag=='map'
 v=root.find("string[@name='chat_history']");return json.loads(v.text) if v is not None else []
def observed():return [json.loads(x) for x in trace.read_text().splitlines()]
def seen(n):assert observed()==F.EXPECTED[:n]
def foreground():
 s=adb('shell','dumpsys','activity','activities').decode(); lines=[x for x in s.splitlines() if 'mResumedActivity:' in x or 'topResumedActivity=' in x];return {v for line in lines for v in re.findall(r'(?<![A-Za-z0-9_.])([A-Za-z0-9_.]+/[A-Za-z0-9_.]+)(?![A-Za-z0-9_.])',line)}=={pkg+'/pl.localagent.ai.MainActivity'}
phase='startup';click_label=None
safe_labels=('Narzędzia i ustawienia','Wyczyść historię rozmowy','Wyczyść','Czat','Ta wiadomość: standardowo')
def bounds(n):
 m=re.fullmatch(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]',n.get('bounds',''))
 if not m:return None
 a,b,c,d=map(int,m.groups())
 return (a,b,c,d) if 0<=a<c and 0<=b<d else None
def candidates(r,label,klass=None):
 return [n for n in r.iter('node') if n.get('package')==pkg and label.casefold() in (n.get('text','').casefold(),n.get('content-desc','').casefold()) and (klass is None or n.get('class')==klass) and n.get('enabled')=='true' and n.get('clickable')=='true' and n.get('visible-to-user','true')!='false' and bounds(n) is not None]
def unique(r,label,klass=None):
 hits=candidates(r,label,klass)
 return hits[0] if len(hits)==1 else None
def click(label,klass=None):
 global click_label
 assert label in safe_labels
 click_label=label
 n=wait_for(lambda r:unique(r,label,klass));assert foreground()
 current=unique(ET.fromstring(dump()),label,klass)
 assert current is not None and bounds(current)==bounds(n) and foreground()
 tap(current)
 click_label=None
def bounded_failure(exc):
 # No raw UI, unexpected text, private data or actual source content in this
 # diagnostic. Only fixed owned controls, count, Boolean match and hash.
 record={'phase':phase,'exception':type(exc).__name__ if type(exc).__name__ in ('AssertionError','RuntimeError','TimeoutExpired','CalledProcessError','ParseError') else 'OtherException','requested_control':click_label if click_label in safe_labels else None}
 try:
  record['main_resumed']=foreground()
  if record['main_resumed']:
   root=ET.fromstring(dump())
   record['main_resumed_after_observation']=foreground()
   record['known_clickable_controls']={label:len(candidates(root,label)) for label in safe_labels}
 except Exception:record['observation_unavailable']=True
 try:
  expected=observed()
  record['trace_count']=len(expected)
  record['exact_locked_prefix']=expected==F.EXPECTED[:len(expected)] and len(expected)<=len(F.EXPECTED)
  record['trace_sha256']=hashlib.sha256(trace.read_bytes()).hexdigest()
 except Exception:record['trace_unavailable']=True
 (out/'native-runtime').mkdir(exist_ok=True)
 (out/'native-runtime/anchor077-failure.txt').write_text(json.dumps(record,ensure_ascii=False,sort_keys=True)+'\n')

def reveal(marker):
 for i in range(20):
  r=ET.fromstring(dump());assert foreground()
  hits=[n for n in r.iter('node') if n.get('package')==pkg and marker in n.get('text','')]
  if hits:return
  scroll=[n for n in r.iter('node') if n.get('package')==pkg and n.get('class')=='android.widget.ScrollView']
  if len(scroll)!=1:time.sleep(.4);continue
  a,b,c,d=map(int,re.findall(r'\d+',scroll[0].get('bounds','')));assert d-b>100
  adb('shell','input','swipe',str((a+c)//2),str(b+30 if i<10 else d-30),str((a+c)//2),str(d-30 if i<10 else b+30),'450');time.sleep(.5)
 capture('unrevealed');raise AssertionError('missing current response marker '+marker)
def send(q,marker,local=False):
 assert q.isascii() and foreground()
 if local:click('Ta wiadomość: standardowo');node('Ta wiadomość: lokalnie')
 send_exact(q);reveal(marker);last_turn(marker,submitted=q);rows=journal();assert rows[-2]['content']==q and marker in rows[-1]['content'];node('Ta wiadomość: standardowo')
 return rows[-1]
def anchor(r):return r.get('anchor') or {}
def prior_unchanged():assert journal()[1]==prior
def no_prior(r):assert not any(x in r['content'] for x in C['prior']['body'])
def source(r,k):
 a=anchor(r);assert a['sources']==C[k]['urls']
 for i,q in enumerate(C[k]['body']):
  assert q in r['content'] and q in a['read_sources'][i]['excerpts'] and a['read_sources'][i]['url']==C[k]['urls'][i]
 assert 'HIDDEN-DECOY-077' not in json.dumps(a)
 return a
with log.open('w') as stream:
 server=subprocess.Popen([sys.executable,str(Path(F.__file__)),str(trace)],stdout=stream,stderr=subprocess.STDOUT);reverse=False
 try:
  for _ in range(50):
   if log.read_text().startswith('READY '):break
   time.sleep(.1)
  assert log.read_text().startswith('READY ') and server.poll() is None
  adb('shell','cmd','connectivity','airplane-mode','enable');adb('shell','svc','wifi','disable');adb('shell','svc','data','disable')
  assert adb('shell','settings','get','global','airplane_mode_on').strip()==b'1'
  def disconnected():
   lines=[x.strip() for x in adb('shell','dumpsys','connectivity').decode().splitlines() if 'Active default network:' in x]
   return len(lines)==1 and lines[0].split(':',1)[1].strip().casefold() in ('none','null')
  for _ in range(30):
   if disconnected():break
   time.sleep(1)
  assert disconnected()
  adb('reverse','tcp:'+str(F.PORT),'tcp:'+str(F.PORT));reverse=True
  adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI')
  assert journal(initial=True)==[];seen(0)
  phase='prior'
  prior=send(C['prior']['question'],'Sprawdziłem publiczne strony');a=source(prior,'prior');seen(3);prior_unchanged()
  phase='same_goal_failed_refresh'
  ref=send(C['refresh'],'Zachowuję poprzednie fragmenty');assert anchor(ref)==a;seen(4);prior_unchanged()
  phase='saved_numbered_reference'
  old=send(C['follow2'],C['prior']['body'][1],True);assert anchor(old)==a;seen(4)
  phase='failed_independent_pair'
  fail=send(C['failed']['question'],'Porównanie niepełne');assert not anchor(fail);seen(8);prior_unchanged()
  phase='held_latest_reference'
  hold=send(C['follow'],'Najpierw zadaj pytanie',True);assert not anchor(hold);no_prior(hold);seen(8)
  phase='explicit_history'
  hist=send(C['history'],'Lokalne wyszukiwanie przeczytanych stron',True);assert all(x in hist['content'] for x in C['prior']['body']) and anchor(hist)['sources']==C['prior']['urls'];seen(8);prior_unchanged()
  phase='new_pair'
  new=send(C['fresh']['question'],'Oba tematy mają odczytane fragmenty');b=source(new,'fresh');seen(12)
  phase='new_numbered_reference'
  newref=send(C['follow'],C['fresh']['body'][0],True);assert anchor(newref)==b;no_prior(newref);seen(12);prior_unchanged()
  (out/'native-runtime').mkdir(exist_ok=True)
  pre_reset={'prior':prior,'failed_same_goal':ref,'old_reference':old,'failed_new_goal':fail,'held_latest':hold,'explicit_history':hist,'new_pair':new,'new_reference':newref,'exact_GET':observed(),'local_only_extra_GET':0,'history_preserved_before_reset':True,'reset_pending':True}
  pre_reset_raw=json.dumps(pre_reset,ensure_ascii=False,separators=(',',':')).encode('utf-8')
  assert len(pre_reset_raw)<=32768
  (out/'native-runtime/anchor077-pre-reset.txt').write_bytes(pre_reset_raw)
  phase='open_settings';click('Narzędzia i ustawienia','android.widget.Button')
  phase='clear_history_control';reveal('Wyczyść historię rozmowy');click('Wyczyść historię rozmowy','android.widget.Button')
  phase='clear_history_confirmation';node('Wyczyścić rozmowę?');click('Wyczyść','android.widget.Button')
  phase='return_chat';click('Czat');node('Bob AI')
  phase='verify_history_empty'
  wait_for(lambda _:journal()==[],timeout=30)
  phase='post_reset_local_history_hold'
  clear=send(C['history'],'Nie znalazłem wszystkich haseł',True);no_prior(clear);assert anchor(clear).get("sources",[])==[];seen(12);assert disconnected()
  (out/'anchor077-proof.txt').write_text(json.dumps({'prior':prior,'failed_same_goal':ref,'old_reference':old,'failed_new_goal':fail,'held_latest':hold,'explicit_history':hist,'new_pair':new,'new_reference':newref,'cleared':clear,'exact_GET':observed(),'local_only_extra_GET':0,'history_preserved_until_explicit_clear':True,'default_network_absent':True},ensure_ascii=False,indent=2))
  # Bounded emitter includes native-runtime .txt, so final receipt is
  # retained, not merely represented by an omitted manifest hash.
  proof=(out/'anchor077-proof.txt').read_bytes();assert len(proof)<=32768
  (out/'native-runtime/anchor077-proof.txt').write_bytes(proof)
  print('PASS actual Android independent-source ownership, failed refresh retained, explicit history, new pair and reset; exact 12 GET local zero.')
 except Exception as exc:
  bounded_failure(exc)
  raise
 finally:
  if reverse:adb('reverse','--remove','tcp:'+str(F.PORT))
  server.terminate();server.wait(timeout=10)
