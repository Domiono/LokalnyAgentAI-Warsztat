"""Real disposable Android UI fixture. Requires installed signed QA build; never a user device."""
import os,time,shlex,json,re,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
from fixtures070 import files
PKG='pl.localagent.ai.bob';DATA='/sdcard/Documents/BobQA';ACT=PKG+'/pl.localagent.ai.MainActivity'
READ='Podaj czestotliwosc probkowania Mono.wav, a w Logo.png rozdzielczosc i liczbe rekordow Tabela.csv.'
CRIT='Czy te wyniki spelniaja warunki: Mono.wav ma dokladnie 8000 Hz i Logo.png ma co najmniej 500 x 400 i Tabela.csv ma dokladnie 2 rekordy?'
ORIG=files()
def storage():
 raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml')
 return ET.fromstring(raw)
def item(key):
 x=storage().find(f"string[@name='{key}']")
 return None if x is None else json.loads(x.text)
def history():return item('chat_history') or []
def find_text(q):
 # Android AlertDialog buttons are rendered in uppercase on API35 (observed WŁĄCZ).
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text')==q or (n.get('class')=='android.widget.Button' and n.get('text','').casefold()==q.casefold())),None))
def pilot_menu():
 tap(node('Narzędzia i ustawienia'))
 tap(node('Plan lokalny (test)'))
def field(label):
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('content-desc')==label),None))
def enter(label,value):
 for attempt in range(3):
  f=field(label);tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
  for i in range(0,len(value),12):
   adb('shell','input','text',shlex.quote(value[i:i+12].replace(' ','%s')));time.sleep(.25)
  try:
   wait_for(lambda r:next((n for n in r.iter('node') if n.get('content-desc')==label and n.get('text')==value),None),timeout=10);return
  except Exception:capture('pilot-input-'+str(attempt))
 raise AssertionError('exact edit field failed')
def wait_checkpoint(predicate):
 until=time.monotonic()+60
 while time.monotonic()<until:
  x=item('local_goal_pilot070_native_HOLD')
  if x and predicate(x['payload']):return x['payload']
  time.sleep(.25)
 raise AssertionError('checkpoint proof not observed')
adb('shell','mkdir','-p',DATA)
for p,b in ORIG.items():
 f=OUT/p;f.write_bytes(b);adb('push',str(f),DATA+'/'+p)
adb('shell','am','start','-W','-n',ACT);time.sleep(5)
tap(node('Projekt:'));tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)))
node('Projekt: BobQA')
pilot_menu();tap(find_text('Włącz'));tap(find_text('Nowy plan'))
enter('Cel odczytu',READ);enter('Warunki porównania',CRIT);tap(find_text('Pokaż plan'))
node('Odczytać te pliki?');node('Warunek: Mono.wav');capture('pilot070-preview')
assert item('local_goal_pilot070_native_HOLD') is None
tap(find_text('Uruchom lokalnie'))
if os.getenv('BOB_PILOT070_DELAY_QA')=='1':
 # Exact production adapter reads/verification unchanged; QA-only delay after
 # actual verified event makes UI stop deterministic. Never ship this delay.
 before=wait_checkpoint(lambda x:any(s['status']=='verified' for s in x['steps']) and x['phase']!='done')
 tap(find_text('Przerwij odczyt'))
 paused=wait_checkpoint(lambda x:x['phase']=='paused')
 assert any(s['status']=='verified' for s in paused['steps'])
 assert history()[-1]['role']=='user'
 capture('pilot070-paused')
 adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5)
 pilot_menu();tap(find_text('Wznów zapisany plan'))
row=wait_checkpoint(lambda x:x['phase']=='done')
assert all(s['status']=='verified' for s in row['steps'])
last_turn('Warunki: 2 spełnionych, 1 niespełnionych.',submitted=READ+'\n'+CRIT)
h=history();assert h[-1]['anchor']['kind']=='local_read_pilot070' and h[-1]['anchor']['status']=='verified'
capture('pilot070-result')
adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5)
pilot_menu();tap(find_text('Wznów zapisany plan'));node('Lokalny wynik zapisany');assert history()==h
for p,b in ORIG.items():assert adb('exec-out','cat',DATA+'/'+p)==b
print('PASS native app UI opt-in, exact typed preview, actual signed result and no duplicate after restart; original files unchanged',flush=True)
