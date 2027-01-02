"""Actual disposable Android API35 research continuity, never live public network."""
import json,os,sys,time,re,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn
from android_input065 import send_exact
import fixture074 as F
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
pkg='pl.localagent.ai.bob';trace=Path('result/certainty074-trace.txt').resolve();log=Path('result/certainty074-server.log').resolve()
BASE='Podstawa poprzedniej odpowiedzi: dokładnie pokazane cytaty z rzeczywiście odczytanych źródeł.'
HOLD='Nie potwierdziłem konkretnego cytatu przypisanego do źródła w tej poprzedniej odpowiedzi.'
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
def send(q,marker,local=True):
 if local:tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie')
 send_exact(q);reveal(marker);last_turn(marker,submitted=q);rows=journal();assert rows[-2]['content']==q
 node('Ta wiadomość: standardowo')
 return rows[-1]
def exact_links(answer,c):
 found=[];bound=None
 for ln in answer.splitlines():
  m=re.fullmatch(r'\[S([1-9])\] (https://[^\s]+)',ln.strip())
  if m:bound=int(m.group(1)),m.group(2);continue
  if ln.startswith('• „') and ln.endswith('”') and bound:found.append([bound[0],ln[3:-1],bound[1]])
  elif not ln.startswith(('Odczyt zapisany:','Publikacja:','Aktualizacja:')):bound=None
 return found
with log.open('w') as stream:
 server=subprocess.Popen([sys.executable,str(Path(F.__file__)),str(trace)],stdout=stream,stderr=subprocess.STDOUT)
 try:
  for i in range(50):
   if log.read_text().startswith('READY '):break
   time.sleep(.1)
  assert log.read_text().startswith('READY ') and server.poll() is None
  adb('reverse','tcp:18714','tcp:18714');adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI')
  assert observed()==[] and journal(initial=True)==[]
  expected=[];proof=[]
  for c in F.CASES:
   r=send(F.query(c),c['sources'][0]['quote'],False);a=r['anchor'];expected+=F.expected(c);assert observed()==expected
   assert a['sources']==F.urls(c) and a['goal_public068']['last_step']['status']=='verified'
   for i,x in enumerate(c['sources']):
    assert x['quote'] in r['content'] and x['quote'] in a['read_sources'][i]['excerpts'] and a['read_sources'][i]['url']==x['url']
   assert 'DECOY-775' not in json.dumps(a,ensure_ascii=False)
   if c['before']:
    r=send(c['before'],'Daty deklarowane');assert observed()==expected and not any(x['quote'] in r['content'] for x in c['sources'])
   r=send(c['certainty'],'To potwierdzenie odczytu, nie automatycznie prawdziwości twierdzeń.')
   assert r['anchor']['read_sources']==a['read_sources'] and observed()==expected
   intended=[[i,x['quote'],x['url']] for i,x in enumerate(c['sources'],1)] if c['expect']=='retain' else []
   assert exact_links(r['content'],c)==intended,(c['id'],r['content'])
   if intended:
    for _,q,_ in intended:reveal(q)
   certainty=r['content'];r=send(c['basis'],BASE if intended else HOLD)
   assert r['anchor']['read_sources']==a['read_sources'] and exact_links(r['content'],c)==intended and observed()==expected
   if intended:
    for _,q,_ in intended:reveal(q)
   assert 'DECOY-775' not in certainty and 'DECOY-775' not in r['content']
   proof.append({'id':c['id'],'returned':intended,'certainty':certainty,'basis':r['content'],'anchor':a});capture('certainty074-'+c['id'])
   if c['id']=='assembly':
    send('Oblicz 7+5*2','= 17');old=send('Pokaz odczyt zrodla S1','Najpierw zadaj pytanie')
    assert not any(z['quote'] in old['content'] for z in c['sources']) and observed()==expected;capture('certainty074-unrelated')
  tap(node('Narzędzia i ustawienia'));tap(reveal('Wyczyść historię rozmowy'));node('Wyczyścić rozmowę?');tap(button('Wyczyść'));tap(node('Czat'));node('Bob AI')
  wait_for(lambda _:journal()==[],timeout=30)
  stale=send('Pokaz odczyt zrodla S1','Najpierw zadaj pytanie')
  assert not any(z['quote'] in stale['content'] for c in F.CASES for z in c['sources']) and observed()==expected
  capture('certainty074-reset')
  result={'cases':proof,'exact_trace':expected,'local_only_extra_gets':0,'history_reset_held':True,'unrelated_hold':True}
  Path('result/certainty074-evidence.txt').write_text(json.dumps(result,ensure_ascii=False,indent=2))
  print('ACTUAL_NATIVE_TRACE='+json.dumps(expected,ensure_ascii=False),flush=True)
  print('PASS actual Android UI certainty source continuity five exact bindings, metadata-only hold, unrelated task/history reset, 10 synthetic GET and local zero.',flush=True)
 finally:
  adb('reverse','--remove','tcp:18714');server.terminate();server.wait(timeout=10)
