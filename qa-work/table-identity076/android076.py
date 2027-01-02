"""Actual disposable Android API35 research continuity, never live public network."""
import json,os,sys,time,re,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn
from android_input065 import send_exact
import fixture076 as F
from common076 import validate,compare_marker
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
pkg='pl.localagent.ai.bob';trace=Path('result/table-identity076-trace.txt').resolve();log=Path('result/table-identity076-server.log').resolve()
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
 stored='Porównaj wiarygodność źródeł S1 i S2.' if q=='Czy zrodla S1 i S2 mowia to samo?' else q
 send_exact(q);reveal(marker);last_turn(marker,submitted=stored);rows=journal();assert rows[-2]['content']==stored
 node('Ta wiadomość: standardowo')
 return rows[-1]
def clear():
 tap(node('Narzędzia i ustawienia'));tap(reveal('Wyczyść historię rozmowy'));node('Wyczyścić rozmowę?');tap(button('Wyczyść'));tap(node('Czat'));node('Bob AI')
 wait_for(lambda _:journal()==[],timeout=30)
with log.open('w') as stream:
 server=subprocess.Popen([sys.executable,str(Path(F.__file__)),str(trace)],stdout=stream,stderr=subprocess.STDOUT)
 try:
  for i in range(50):
   if log.read_text().startswith('READY '):break
   time.sleep(.1)
  assert log.read_text().startswith('READY ') and server.poll() is None
  adb('reverse','tcp:18720','tcp:18720');adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI')
  assert observed()==[] and journal(initial=True)==[]
  expected=[];proof=[]
  for c in F.CASES:
   q=F.query(c);h=send(q,'Ta wiadomość jest lokalna. Nie wysłałem publicznego ani zdalnego zapytania.');assert observed()==expected
   initial=send(q,'Jawne nagłówki kolumn',False);a=initial['anchor'];expected+=F.expected(c);assert observed()==expected
   request='Czy zrodla S1 i S2 mowia to samo?';result=send(request,compare_marker(c))
   assert observed()==expected
   pairs=validate(c,initial['content'],a,result['content'],result['anchor'])
   for p in pairs:
    for line in p['lines']:reveal(line)
   capture('table-identity076-'+c['id'])
   send('Oblicz 7+5*2','= 17')
   stale=send(request,'Potrzebuję odpowiedzi z potwierdzonymi odczytami')
   assert all(u not in stale['content'] for u in F.urls(c)) and observed()==expected
   clear();old=send(request,'Potrzebuję odpowiedzi z potwierdzonymi odczytami')
   assert all(u not in old['content'] for u in F.urls(c)) and observed()==expected
   clear()
   proof.append({'id':c['id'],'initial':initial['content'],'anchor':a,'answer':result['content'],'pairs':pairs,'stale_owner_held':True,'reset_held':True})
  assert expected==F.TRACE and observed()==expected and len(proof)==4 and sum(len(x['pairs']) for x in proof)==2
  data={'cases':proof,'exact_trace':expected,'local_only_extra_gets':0,'history_reset_held':True,'unrelated_hold':True}
  native=Path('result/native-runtime');native.mkdir(exist_ok=True)
  for record in proof:
   text=json.dumps(record,ensure_ascii=False,indent=2);assert len(text.encode())<=32768
   (native/('table-identity076-case-'+record['id']+'.txt')).write_text(text,encoding='utf-8')
  summary={**data,'cases':[x['id'] for x in proof],'exact_pairs':2}
  Path('result/table-identity076-evidence.txt').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
  print('ACTUAL_NATIVE_TRACE='+json.dumps(expected,ensure_ascii=False),flush=True)
  print('PASS actual Android UI table identity comparison two exact pairs, two holds, 12 synthetic GET and local zero; owner reset.',flush=True)
 finally:
  adb('reverse','--remove','tcp:18720');server.terminate();server.wait(timeout=10)
