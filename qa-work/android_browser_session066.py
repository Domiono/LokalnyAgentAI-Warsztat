"""Actual disposable UI: WWW panel back/forward/share and visual open."""
import os,sys,time,shlex,re,xml.etree.ElementTree as ET,json
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bob-python'))
from browser_session_fixture066 import A,B,C,QUERY,BODY_C,URLS
adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(8)
tap(node('Przeglądarka Boba'))
field=lambda root:next((n for n in root.iter('node') if n.get('class')=='android.widget.EditText'),None)
def enter(value):
 for attempt in range(3):
  e=wait_for(field);tap(e);time.sleep(.4);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
  for piece in range(0,len(value),12):adb('shell','input','text',shlex.quote(value[piece:piece+12].replace(' ','%s')));time.sleep(.3)
  try:wait_for(lambda root:field(root) if field(root) is not None and field(root).get('text','')==value else None,timeout=8);return
  except Exception:pass
 raise RuntimeError('Cannot enter exact browser query')
def reveal(text):
 for i in range(20):
  root=ET.fromstring(dump());found=next((n for n in root.iter('node') if text in n.get('text','') and n.get('class')=='android.widget.Button'),None)
  if found is not None:return found
  sv=next(n for n in root.iter('node') if n.get('class')=='android.widget.ScrollView');a,b,c,d=map(int,re.findall(r'\d+',sv.get('bounds','')));x=(a+c)//2;y1,y2=(d-40,b+40) if i<10 else (b+40,d-40)
  adb('shell','input','swipe',str(x),str(y1),str(x),str(y2),'450');time.sleep(.6)
 capture('browser066-missing-link');raise RuntimeError('Missing actual browser link '+text)
def current(address):
 wait_for(lambda root:field(root) if field(root) is not None and field(root).get('text','')==address else None,timeout=30)
enter(QUERY);tap(node('Sieć'));node('Odczyt gotowy');tap(reveal('Alpha'));current(A)
tap(node('Pełna strona'));node('Publiczny podgląd: '+A);capture('browser066-visual');adb('shell','input','keyevent','4');current(A)
tap(reveal('Czytaj Beta'));current(B)
tap(node('Wstecz'));current(A);tap(node('Dalej'));current(B);node('bez ponownego połączenia')
tap(reveal('Nieudany odczyt'));node('HTTP 404');current(B)
tap(node('Wstecz'));current(A);tap(reveal('Czytaj Gamma'));current(C)
assert node('Dalej').get('enabled')=='false';capture('browser066-current');tap(node('Do rozmowy'));node(BODY_C);last_turn(BODY_C,submitted='Przenieś do rozmowy odczyt: '+C);capture('browser066-shared')
raw=adb('exec-out','run-as','pl.localagent.ai.bob','cat','shared_prefs/private_agent.xml');data=json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text);assert data[-1]['anchor']['url']==C,data[-1]
log=adb('logcat','-d','-s','BobBrowser066QA:I').decode();assert log.count('search '+QUERY)==1,log
for u in URLS:assert log.count('read '+u)==1,log
assert 'visual '+A in log,log
print('PASS Android actual WWW browser: cached backward/forward, failure preserves current, visual open and exact no-refetch transfer',flush=True)
