"""Actual API35 UI proposal; synthetic local HTTP only, exact latest persisted source evidence."""
import json,os,sys,time,shlex,re,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn
from android_input065 import send_exact
import fixture074 as F
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
pkg='pl.localagent.ai.bob'
trace=Path('result/details074-trace.txt').resolve()
log=Path('result/details074-server.log').resolve()
def observed():return [json.loads(x) for x in trace.read_text().splitlines()]
def journal(initial=False):
 # Previously proven strict fresh-state absence check, no parse error fallback.
 if initial:
  def check(*args):return subprocess.run(['adb','shell','run-as',pkg,*args],capture_output=True,timeout=40)
  private=check('test','-d','.');assert private.returncode==0 and not private.stdout and not private.stderr
  missing=[]
  for name in ('shared_prefs/private_agent.xml','shared_prefs/private_agent.xml.bak'):
   exists=check('test','-e',name);assert exists.returncode in (0,1) and not exists.stdout and not exists.stderr
   missing.append(exists.returncode==1)
  if all(missing):return []
 raw=adb('exec-out','run-as',pkg,'cat','shared_prefs/private_agent.xml');root=ET.fromstring(raw);assert root.tag=='map'
 v=root.find("string[@name='chat_history']");return json.loads(v.text) if v is not None else []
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
  adb('reverse','tcp:18714','tcp:18714');adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI')
  assert observed()==[] and journal(initial=True)==[]
  expected=F.expected(F.CASES[0]);proof=[];c=F.CASES[0]
  q=F.query(c);send_exact(q);reveal(c['good']);last_turn(c['good'],submitted=q);r=journal()[-1];a=r['anchor']
  assert observed()==expected and a['sources']==[F.url(c)] and a['goal_public068']['last_step']['status']=='verified'
  assert c['bad'] not in r['content'] and c['bad'] not in json.dumps(a,ensure_ascii=False)
  held='Ta wiadomość jest lokalna. Nie wysłałem publicznego ani zdalnego zapytania.'
  for c in F.CASES:
   # Current one-turn scope may remain local after a cached share; change it
   # explicitly before the next approved source read, never automatically.
   root=ET.fromstring(dump());local=next((x for x in root.iter('node') if 'Ta wiadomość: lokalnie' in x.get('text','')),None)
   if local is not None:tap(local);node('Ta wiadomość: standardowo')
   tap(node('Przeglądarka Boba'));tap(button('Przegląd cytatów (test)'));node('Włącz przegląd cytatów');tap(button('Zatwierdź dokładnie'));node('Przegląd gotowy')
   enter(F.url(c));tap(button('Otwórz'));node('Odczyt gotowy.');node(c['good']);expected.append([F.WEB,'/'+c['id']]);assert observed()==expected
   tap(button('Przegląd cytatów (test)'));node('Przypnij aktualny odczyt');tap(node('Przypnij aktualny odczyt'));node('Przypiąć odczyt?');node(c['good']);tap(button('Zatwierdź dokładnie'));node('Przypięto zachowany odczyt')
   tap(button('WWW: standardowo'));node('WWW: lokalnie (bez nowych połączeń)');tap(button('Otwórz'));node(held);node(c['good']);assert observed()==expected
   tap(button('Do rozmowy'));reveal(c['good']);pair=journal();a=pair[-1]['anchor'];assert pair[-2]['content'].startswith('Przenieś do rozmowy odczyt:') and a['kind']=='web' and a['url']==F.url(c)
   assert c['good'] in a['excerpts'] and len(a.get('links',[]))==c['links'] and len(a.get('table_capture',{}).get('tables',[]))==c['tables']
   if c['summary']:assert c['summary'] in a['excerpts']
   if c['bad']:assert c['bad'] not in json.dumps(a,ensure_ascii=False) and c['bad'] not in pair[-1]['content']
   capture('details074-'+c['id']);follow=None
   if c['bad']:
    # Scope is local after sharing cached evidence; select it only if needed.
    root=ET.fromstring(dump());local=next((x for x in root.iter('node') if 'Ta wiadomość: lokalnie' in x.get('text','')),None)
    if local is None:tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie')
    q='Znajdz na tej stronie "'+c['bad']+'"';marker='Nie znalazłem dokładnego wyrażenia w potwierdzonej zapisanej treści';send_exact(q);reveal(marker);last_turn(marker,submitted=q);last=journal()[-1];follow=last['content']
    assert last['anchor']==a and c['bad'] not in follow;assert observed()==expected
   proof.append({'id':c['id'],'url':F.url(c),'source':a,'followup':follow})
  # User-controlled owner reset after leaving browser; local new owner no read.
  root=ET.fromstring(dump());local=next((x for x in root.iter('node') if 'Ta wiadomość: lokalnie' in x.get('text','')),None)
  if local is None:tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie')
  tap(node('Przeglądarka Boba'));node('WWW: lokalnie (bez nowych połączeń)');tap(button('Przegląd cytatów (test)'));node('Włącz przegląd cytatów');assert observed()==expected
  result={'cases':proof,'exact_trace':expected,'local_only_extra_gets':0,'owner_reset':True}
  Path('result/details074-evidence.txt').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print('ACTUAL_NATIVE_TRACE='+json.dumps(expected,ensure_ascii=False),flush=True)
  print('PASS actual Android UI closed details signed direct eight sources, 10 synthetic GET, local zero, owner reset.',flush=True)
 finally:
  adb('reverse','--remove','tcp:18714');server.terminate();server.wait(timeout=10)
