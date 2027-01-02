"""Actual API35 chat UI, scoped synthetic only; no visual renderer or inference."""
import json,os,sys,time,re,subprocess,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn
from android_input065 import send_exact
import fixture079 as F
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').strip()==b'emulator-5554'
pkg='pl.localagent.ai.bob';C=F.C;out=Path('result').resolve();trace=out/'body079-trace.txt';log=out/'body079-server.log'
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
 (out/'native-runtime/body079-failure.txt').write_text(json.dumps(record,ensure_ascii=False,sort_keys=True)+'\n')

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
  checks=[]
  for n,c in enumerate(C,1):
   phase=c['id']+'-read';r=send('Otworz '+c['url'],'Odczytałem publiczną stronę:');seen(n)
   assert anchor(r)['url']==c['url'] and anchor(r)['page_body_indexes069']
   phase=c['id']+'-page';marker=c['body'] if c['expected']=='body' else 'Nie znalazłem pasującego fragmentu'
   answer=send('Znajdz na tej stronie '+c['query'],marker,True);seen(n)
   assert all(v not in answer['content'] for v in c['forbidden'])
   phase=c['id']+'-history';hist=send('Przeszukaj zapisane strony '+c['query'],c['body'] if c['expected']=='body' else 'Nie znalazłem wszystkich haseł',True);seen(n)
   assert all(v not in hist['content'] for v in c['forbidden']) and (c['url'] in anchor(hist).get('sources',[]))==(c['expected']=='body')
   checks.append({'id':c['id'],'page':answer,'history':hist})
  phase='restart';before=journal()
  adb('shell','am','force-stop',pkg);adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI');assert foreground() and journal()==before
  c=C[0];restart=send('Przeszukaj zapisane strony '+c['query'],c['body'],True);seen(4)
  assert anchor(restart)['sources']==[c['url']] and all(v not in restart['content'] for v in c['forbidden'])
  phase='numbered-source-pair';pair=send(F.PAIR_QUERY,'Porównuję wyłącznie dwa wskazane adresy');seen(6)
  assert anchor(pair)['sources']==[x['url'] for x in F.PAIR] and all(x['body'] in pair['content'] for x in F.PAIR)
  numbered=[]
  for i,c in enumerate(F.PAIR,1):
   phase='numbered-source-'+str(i);r=send('Znajdz w zrodle S'+str(i)+': '+c['query'],c['body'],True);seen(6)
   assert all(v not in r['content'] for v in c['forbidden']) and anchor(r)['sources']==anchor(pair)['sources']
   numbered.append(r)
  phase='open_settings';click('Narzędzia i ustawienia','android.widget.Button')
  phase='clear_history_control';reveal('Wyczyść historię rozmowy');click('Wyczyść historię rozmowy','android.widget.Button')
  phase='clear_history_confirmation';node('Wyczyścić rozmowę?');click('Wyczyść','android.widget.Button')
  phase='return_chat';click('Czat');node('Bob AI')
  phase='verify_history_empty';wait_for(lambda _:journal()==[],timeout=30)
  phase='post_reset_local_history_hold';clear=send('Przeszukaj zapisane strony '+C[0]['query'],'Nie znalazłem wszystkich haseł',True);assert anchor(clear).get("sources",[])==[] and C[0]['body'] not in clear['content'];seen(6);assert disconnected()
  (out/'native-runtime').mkdir(exist_ok=True)
  record={'cases':checks,'restart':restart,'pair':pair,'numbered':numbered,'cleared':clear,'exact_GET':observed(),'exact_chat_inputs':17,'local_only_extra_GET':0,'history_restart_and_clear':True,'default_network_absent':True}
  raw=json.dumps(record,ensure_ascii=False,separators=(',',':')).encode('utf-8');assert len(raw)<=32768
  (out/'body079-proof.txt').write_bytes(raw);(out/'native-runtime/body079-proof.txt').write_bytes(raw)
  print('PASS actual Android UI body provenance, local history/restart and numbered source, exact 6 GET local zero.')
 except Exception as exc:
  bounded_failure(exc)
  raise
 finally:
  if reverse:adb('reverse','--remove','tcp:'+str(F.PORT))
  server.terminate();server.wait(timeout=10)
