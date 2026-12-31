"""Focused Android UI gate, disposable emulator only. No model download."""
import os,time,shlex,json,xml.etree.ElementTree as ET
from android_controls import adb,capture,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
from fixtures070 import files
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';DATA='/sdcard/Documents/BobQA';ACT=PKG+'/pl.localagent.ai.MainActivity'
READ='Podaj czestotliwosc probkowania Mono.wav, a w Logo.png rozdzielczosc i liczbe rekordow Tabela.csv.'
CRIT='Czy te wyniki spelniaja warunki: Mono.wav ma dokladnie 8000 Hz i Logo.png ma co najmniej 500 x 400 i Tabela.csv ma dokladnie 2 rekordy?'
ORIG=files()
def storage():return ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'))
def item(key):
 x=storage().find(f"string[@name='{key}']");return None if x is None else json.loads(x.text)
def history():return item('chat_history') or []
def find_text(q):
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text')==q or (n.get('class')=='android.widget.Button' and n.get('text','').casefold()==q.casefold())),None))
def menu(label):tap(node('Narzędzia i ustawienia'));tap(node(label))
def enter(label,value):
 for attempt in range(3):
  f=wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('content-desc')==label),None));tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
  for i in range(0,len(value),12):
   adb('shell','input','text',shlex.quote(value[i:i+12].replace(' ','%s')));time.sleep(.25)
  try:
   wait_for(lambda r:next((n for n in r.iter('node') if n.get('content-desc')==label and n.get('text')==value),None),timeout=10);return
  except Exception:capture('frame-input-'+str(attempt))
 raise AssertionError('exact edit field failed')
def draft(q):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==q),None))
adb('shell','mkdir','-p',DATA)
for p,b in ORIG.items():
 f=OUT/p;f.write_bytes(b);adb('push',str(f),DATA+'/'+p)
adb('shell','am','start','-W','-n',ACT);time.sleep(5)
assert b'.gguf' not in adb('shell','run-as',PKG,'ls','files')
tap(node('Projekt:'));tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
menu('Plan lokalny (test)');tap(find_text('Włącz'));tap(find_text('Nowy plan'))
enter('Cel odczytu',READ);enter('Warunki porównania',CRIT);tap(find_text('Pokaż plan'))
node('Odczytać te pliki?');tap(find_text('Uruchom lokalnie'))
last_turn('Warunki: 2 spełnionych, 1 niespełnionych.',submitted=READ+'\n'+CRIT)
h=history();assert h[-1]['anchor']['kind']=='local_read_pilot070' and h[-1]['anchor']['status']=='verified'
menu('Doprecyzowanie rozmowy (test)');tap(find_text('Włącz'))
q='Co z tego wynika?';send_exact(q);node('Nowe zadanie czy poprzedni potwierdzony wynik?');draft(q)
assert history()==h and item('conversation_frame070_HOLD')['payload']['phase']=='offered'
capture('frame070-choice');tap(find_text('Pokaż poprzedni potwierdzony wynik'))
node('Pokazuję poprzedni wynik.');node('Poprzedni potwierdzony wynik (nie sprawdzałem go ponownie)');assert history()==h
assert item('conversation_frame070_HOLD')['payload']['phase']=='consumed'
capture('frame070-historical')
# Real force-stop retains old historical receipt but no automatic replay.
adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5);assert history()==h
send_exact(q);node('Nowe zadanie czy poprzedni potwierdzony wynik?');tap(find_text('Nowe zadanie'));node('Dopisz nowy cel wprost.');draft(q)
assert history()==h and item('local_goal_pilot_active070_HOLD') is None and item('local_goal_pilot070_native_HOLD') is None
send_exact('Sprawdz strukture CSV w pliku Tabela.csv');last_turn('CSV:',submitted='Sprawdz strukture CSV w pliku Tabela.csv')
send_exact('Napisz krotka opowiesc o jesiennym lesie.');last_turn('Nie mam teraz dostępnego modelu tekstowego.',submitted='Napisz krotka opowiesc o jesiennym lesie.')
h2=history();send_exact('Dopisz do tego zakonczenie.');node('Nowe zadanie czy wracamy do przerwanego polecenia?')
tap(find_text('Wróć do przerwanego polecenia'));node('Polecenie czeka.');draft('Napisz krotka opowiesc o jesiennym lesie.');assert history()==h2
for p,b in ORIG.items():assert adb('exec-out','cat',DATA+'/'+p)==b
capture('frame070-retry')
print('PASS FRAME070 ANDROID_API35_UI',flush=True)
