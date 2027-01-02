"""Actual API35 chat UI, scoped synthetic only; no visual renderer or inference."""
import json,os,sys,time,re,subprocess,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn
from android_input065 import send_exact
import fixture078 as F
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').strip()==b'emulator-5554'
pkg='pl.localagent.ai.bob';out=Path('result').resolve();trace=out/'claim-copy078-trace.txt';log=out/'claim-copy078-server.log'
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
 (out/'native-runtime/claim-copy078-failure.txt').write_text(json.dumps(record,ensure_ascii=False,sort_keys=True)+'\n')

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

def disconnected():
 lines=[x.strip() for x in adb('shell','dumpsys','connectivity').decode().splitlines() if 'Active default network:' in x]
 return len(lines)==1 and lines[0].split(':',1)[1].strip().casefold() in ('none','null')
with log.open('w') as stream:
 server=subprocess.Popen([sys.executable,str(Path(F.__file__)),str(trace)],stdout=stream,stderr=subprocess.STDOUT);reverse=False
 try:
  for _ in range(50):
   if log.read_text().startswith('READY '):break
   time.sleep(.1)
  assert log.read_text().startswith('READY ') and server.poll() is None
  adb('shell','cmd','connectivity','airplane-mode','enable');adb('shell','svc','wifi','disable');adb('shell','svc','data','disable')
  assert adb('shell','settings','get','global','airplane_mode_on').strip()==b'1'
  for _ in range(30):
   if disconnected():break
   time.sleep(1)
  assert disconnected()
  adb('reverse','tcp:'+str(F.PORT),'tcp:'+str(F.PORT));reverse=True
  adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI')
  assert journal(initial=True)==[];seen(0)
  proof=[];count=0
  for i,c in enumerate(F.CASES):
   if i:
    # Each locked rate/cooldown test runs in a newly launched owned app
    # process; persisted chat/settings remain intact, no hidden reset.
    phase=c['id']+'-restart'
    before=journal();adb('shell','am','force-stop',pkg);adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI')
    assert journal()==before and disconnected();seen(count)
   phase=c['id']+'-claim'
   question='Sprawdz w internecie, czy '+c['input_claim']
   conflict=c['expected'] in ('conflict','conflict-first')
   marker='Odczytane deklaracje są sprzeczne.' if conflict else 'Znalazłem dosłowną deklarację zgodną'
   r=send(question,marker);a=anchor(r);count+=len(c['trace']);seen(count)
   expected_indices=c['first']+([2] if c['expected']=='conflict' else [])
   assert a['sources']==[c['urls'][x] for x in expected_indices]
   assert len(a['read_sources'])==len(expected_indices)
   for idx,source in zip(expected_indices,a['read_sources']):
    quote=c['negative'] if idx==2 else c['claim']+'.'
    assert source['url']==c['urls'][idx] and quote in source['excerpts'] and quote in r['content']
   assert 'UNVERIFIED 9999' not in json.dumps(r,ensure_ascii=False)
   assert ('Odczytane deklaracje są sprzeczne.' in r['content'])==conflict
   if c['id']=='copy-unavailable':assert 'Nie ponawiam automatycznie.' in r['content']
   if c['id']=='unknown-provider-scope':assert 'Nie zmieniam źródła wyszukiwania.' in r['content']
   phase=c['id']+'-local-citations'
   follow=send('Czy te zrodla potwierdzaja, ze '+c['input_claim']+'?', 'Odczytane deklaracje są sprzeczne.' if conflict else 'Znalazłem deklaracje tylko w jednym kierunku',True)
   assert anchor(follow)['sources']==a['sources'] and anchor(follow)['read_sources']==a['read_sources'];seen(count)
   phase=c['id']+'-local-new-goal'
   held=send(question,'Nie znalazłem jednoznacznej dosłownej deklaracji',True)
   assert not anchor(held) and not any(q in held['content'] for q in (c['claim']+'.',c['negative']));seen(count);assert disconnected()
   proof.append({'case':c['id'],'claim':r,'local_followup':follow,'local_new_goal':held,'exact_case_trace':c['trace'],'no_extra_local_GET':True})
   (out/'native-runtime').mkdir(exist_ok=True)
   receipt=json.dumps(proof[-1],ensure_ascii=False,separators=(',',':')).encode();assert len(receipt)<=32768
   (out/'native-runtime'/('claim-copy078-'+c['id']+'.txt')).write_bytes(receipt)
  assert count==19 and observed()==F.EXPECTED
  (out/'native-runtime/claim-copy078-summary.txt').write_text(json.dumps({'actual_cases':5,'exact_GET':observed(),'local_only_extra_GET':0,'all_process_restarts_preserved_history':True,'unknown_scope_was_test_fixture_mask_after_general_parser':True,'default_network_absent':True},ensure_ascii=False,indent=2))
  print('PASS actual Android copied-source bounded complementary query, contradiction,429 no fallback, duplicate no reread, unknown scope hold, local zero; exact 19 GET.')
 except Exception as exc:
  bounded_failure(exc)
  raise
 finally:
  if reverse:adb('reverse','--remove','tcp:'+str(F.PORT))
  server.terminate();server.wait(timeout=10)
