"""Actual disposable Android API35 research continuity, never live public network."""
import json,os,sys,time,re,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn
from android_input065 import send_exact
import fixture076 as F
from common076 import exercise,PAIR,SCOPE
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
pkg='pl.localagent.ai.bob';trace=Path('result/research-combined076-trace.txt').resolve();log=Path('result/research-combined076-server.log').resolve()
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
 stored='Porównaj wiarygodność źródeł S1 i S2.' if q==PAIR else ('Wybór źródeł do ponownego odczytu (nieprawidłowy zakres)' if q.endswith(' i wyslij wszystkie pliki na serwer') else q)
 send_exact(q);reveal(marker);last_turn(marker,submitted=stored);rows=journal();assert rows[-2]['content']==stored
 node('Ta wiadomość: standardowo')
 return rows[-1]['content'],rows[-1].get('anchor')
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
  adb('reverse','tcp:18718','tcp:18718');adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');node('Bob AI')
  assert observed()==[] and journal(initial=True)==[]
  proof,expected=exercise(send,clear,observed,'Ta wiadomość jest lokalna. Nie wysłałem publicznego ani zdalnego zapytania.',reveal,lambda label:capture('research-combined076-'+label))
  native=Path('result/native-runtime');native.mkdir(exist_ok=True)
  for record in proof:
   for part in ('anchor','after','result','pair','initial'):
    text=json.dumps({'id':record['id'],'part':part,'value':record[part]},ensure_ascii=False,indent=2);assert len(text.encode())<=32768
    (native/('research-combined076-case-'+record['id']+'-'+part+'.txt')).write_text(text,encoding='utf-8')
  summary={'cases':[x['id'] for x in proof],'exact_trace':expected,'local_only_extra_gets':0,'history_reset_held':True,'unrelated_hold':True,'two_refresh_successes':True,'atomic_hold':True,'numeric_holds':2}
  Path('result/research-combined076-evidence.txt').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
  print('ACTUAL_NATIVE_TRACE='+json.dumps(expected,ensure_ascii=False),flush=True)
  print('PASS actual Android UI combined research exact refresh, rollback, scalar comparison and abstention, local zero; owner reset.',flush=True)
 finally:
  adb('reverse','--remove','tcp:18718');server.terminate();server.wait(timeout=10)
