"""Actual API35 UI proposal; synthetic local HTTP only, exact latest persisted source evidence."""
import json,os,sys,time,shlex,re,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn
from android_input065 import send_exact
import fixture073 as F
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
pkg='pl.localagent.ai.bob'
trace=Path('result/dialog073-trace.txt').resolve()
log=Path('result/dialog073-server.log').resolve()
def observed():return [json.loads(x) for x in trace.read_text().splitlines()]
def journal(initial=False):
 # On a freshly cleared emulator, Android need not create preferences until
 # the first write. Prove absence using run-as, never treat bad XML as empty.
 if initial:
  def check(*args):
   return subprocess.run(['adb','shell','run-as',pkg,*args],capture_output=True,timeout=40)
  private=check('test','-d','.')
  assert private.returncode==0 and not private.stdout and not private.stderr, 'private app directory inaccessible'
  missing=[]
  for name in ('shared_prefs/private_agent.xml','shared_prefs/private_agent.xml.bak'):
   exists=check('test','-e',name)
   assert exists.returncode in (0,1) and not exists.stdout and not exists.stderr, 'preferences existence inspection failed'
   missing.append(exists.returncode==1)
  if all(missing):return []
 raw=adb('exec-out','run-as',pkg,'cat','shared_prefs/private_agent.xml')
 root=ET.fromstring(raw);assert root.tag=='map'
 value=root.find("string[@name='chat_history']")
 return json.loads(value.text) if value is not None else []
def reveal(text):
 for i in range(20):
  r=ET.fromstring(dump());hits=[n for n in r.iter('node') if text in n.get('text','')]
  if hits:return hits[-1]
  scroll=next((n for n in r.iter('node') if n.get('class')=='android.widget.ScrollView'),None)
  if scroll is None:time.sleep(.4);continue
  a,b,c,d=map(int,re.findall(r'\d+',scroll.get('bounds','')));x=(a+c)//2;y1,y2=(b+30,d-30) if i<10 else (d-30,b+30)
  adb('shell','input','swipe',str(x),str(y1),str(x),str(y2),'450');time.sleep(.5)
 capture('unrevealed');raise AssertionError('missing actual visible answer '+text)
def button(text):
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.Button' and n.get('enabled')=='true' and n.get('text','').casefold()==text.casefold()),None),timeout=30)
def enter(value):
 field=lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText'),None)
 for _ in range(3):
  f=wait_for(field);tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
  for i in range(0,len(value),10):adb('shell','input','text',shlex.quote(value[i:i+10].replace(' ','%s')));time.sleep(.15)
  try:
   wait_for(lambda r:field(r) if field(r) is not None and field(r).get('text')==value else None,timeout=8)
   adb('shell','input','keyevent','4');return
  except RuntimeError:pass
 raise AssertionError('exact browser input missing')
with log.open('w') as stream:
 server=subprocess.Popen([sys.executable,str(Path(F.__file__)),str(trace)],stdout=stream,stderr=subprocess.STDOUT)
 try:
  for i in range(50):
   if log.read_text().startswith('READY '):break
   time.sleep(.1)
  assert log.read_text().startswith('READY ') and server.poll() is None
  adb('reverse','tcp:18713','tcp:18713')
  adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI')
  assert observed()==[] and journal(initial=True)==[]
  expected=[];proof=[]
  for c in F.CASES:
   q=F.query(c);send_exact(q);reveal(c['good']);last_turn(c['good'],submitted=q);r=journal()[-1];a=r['anchor']
   assert a['sources']==[F.url(c)] and a['goal_public068']['last_step']['status']=='verified',a
   data=a['read_sources'][0];assert c['good'] in data['excerpts']
   if c['bad']:assert c['bad'] not in r['content'] and c['bad'] not in json.dumps(data,ensure_ascii=False)
   if c['id']=='certificate':assert not data.get('links') and not data.get('table_capture',{}).get('tables')
   if c['id']=='ordinary':assert data.get('links') # generic receipt omits unused tables; direct signed read checks below
   expected+=F.expected(c);assert observed()==expected,(c['id'],observed(),expected)
   capture('dialog073-'+c['id']);proof.append({'id':c['id'],'url':F.url(c),'quote':c['good'],'actual_source':data})
  # Explicit local-only message must not reach lower search or source.
  tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie')
  q=F.query(F.CASES[0]);send_exact(q);held='Ta wiadomość jest lokalna. Nie wysłałem publicznego ani zdalnego zapytania.';reveal(held);last_turn(held,submitted=q)
  assert observed()==expected;node('Ta wiadomość: standardowo')
  # Generic research only includes table captures if used. Verify the
  # actual direct signed browser capture for both closed and ordinary tables,
  # after explicit reads and sharing the retained result with no extra GET.
  for slug in ('certificate','ordinary'):
   c=next(x for x in F.CASES if x['id']==slug)
   tap(node('Przeglądarka Boba'));tap(button('Przegląd cytatów (test)'));node('Włącz przegląd cytatów');tap(button('Zatwierdź dokładnie'));node('Przegląd gotowy')
   enter(F.url(c));tap(button('Otwórz'));node('Odczyt gotowy.');node(c['good']);expected.append([F.WEB,'/'+c['id']]);assert observed()==expected
   tap(button('Przegląd cytatów (test)'));node('Przypnij aktualny odczyt');tap(node('Przypnij aktualny odczyt'));node('Przypiąć odczyt?');node(c['good']);tap(button('Zatwierdź dokładnie'));node('Przypięto zachowany odczyt')
   if slug=='ordinary':
    tap(button('WWW: standardowo'));node('WWW: lokalnie (bez nowych połączeń)');tap(button('Otwórz'));node(held);node(c['good']);assert observed()==expected;capture('dialog073-owner-local')
   tap(button('Do rozmowy'));reveal(c['good']);pair=journal();r=pair[-1];a=r['anchor']
   assert pair[-2]['content'].startswith('Przenieś do rozmowy odczyt:') and a['kind']=='web' and a['url']==F.url(c),a
   assert c['good'] in a['excerpts']
   if slug=='certificate':assert 'ART-661' not in json.dumps(a,ensure_ascii=False) and not a.get('links') and not a.get('table_capture',{}).get('tables')
   else:assert len(a['links'])==1 and len(a['table_capture']['tables'])==1
   assert observed()==expected;proof.append({'id':'signed-direct-'+slug,'url':F.url(c),'quote':c['good'],'actual_source':a});capture('dialog073-signed-'+slug)
   if slug=='certificate':
    for q,marker in [('Znajdz na tej stronie "ART-661"','Nie znalazłem dokładnego wyrażenia w potwierdzonej zapisanej treści'),('Znajdz na tej stronie "Merdol nie"','Dokładne wyrażenie w rzeczywiście zapisanej treści')]:
     tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie')
     send_exact(q);reveal(marker);last_turn(marker,submitted=q)
     last=journal()[-1];assert last['anchor']==a and 'ART-661' not in last['content']
     if 'Merdol nie' in q:assert c['good'] in last['content']
     assert observed()==expected;capture('dialog073-local-follow-'+('visible' if 'Merdol nie' in q else 'hidden'))
  node('Ta wiadomość: lokalnie');tap(node('Przeglądarka Boba'));node('WWW: lokalnie (bez nowych połączeń)')
  tap(button('Przegląd cytatów (test)'));node('Włącz przegląd cytatów');assert observed()==expected;capture('dialog073-owner-reset')
  result={'cases':proof,'exact_trace':expected,'local_only_extra_gets':0,'owner_reset':True,'local_followups':2}
  Path('result/dialog073-evidence.txt').write_text(json.dumps(result,ensure_ascii=False,indent=2))
  print('ACTUAL_NATIVE_TRACE='+json.dumps(expected,ensure_ascii=False),flush=True)
  print('PASS actual Android UI closed-dialog exact visible source citations, ordinary links/table, local-only zero and signed owner reset and exact local followups; 14 synthetic GET only.',flush=True)
 finally:
  adb('reverse','--remove','tcp:18713');server.terminate();server.wait(timeout=10)
