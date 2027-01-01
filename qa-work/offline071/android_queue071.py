"""Disposable emulator gate. First transition reachable; second deliberately forced old scope.
Requires exact inject_queue071 and reviewed provider-cut inject on private test APK.
"""
import os,time,shlex,json,atexit,xml.etree.ElementTree as ET
from android_controls import adb,capture,node,tap,wait_for,last_turn,OUT
from android_input065 import send_exact
from fixtures070 import files
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';DATA='/sdcard/Documents/BobQA';ACT=PKG+'/pl.localagent.ai.MainActivity';ORIG=files()
READ='Podaj czestotliwosc probkowania Mono.wav, a w Logo.png rozdzielczosc i liczbe rekordow Tabela.csv.'
CRIT='Czy te wyniki spelniaja warunki: Mono.wav ma dokladnie 8000 Hz i Logo.png ma co najmniej 500 x 400 i Tabela.csv ma dokladnie 2 rekordy?'
LOCAL='Wyszukaj w Wikipedii dyfuzja';STD='Wyszukaj w Wikipedii kompresja'
def storage():return ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'))
def item(key):
 x=storage().find(f"string[@name='{key}']");return None if x is None else json.loads(x.text)
def history():return item('chat_history') or []
ORPHAN={'role':'assistant','content':'Poprzednie zadanie nie ma zapisanej odpowiedzi. Nie potwierdzam jego wykonania.','anchor':{'kind':'interrupted_generation'}}
def assert_after_orphan(before,submitted):
 after=history();assert len(after)==len(before)+3 and after[:len(before)]==before,(before,after)
 assert after[len(before)]==ORPHAN,after[len(before)]
 assert after[-2].get('role')=='user' and after[-2].get('content')==submitted
 assert after[-1].get('role')=='assistant' and (after[-1].get('anchor') or {}).get('kind')!='local_read_pilot070'
 assert sum(row.get('content')==submitted and row.get('role')=='user' for row in after)==sum(row.get('content')==submitted and row.get('role')=='user' for row in before)+1
def log():return adb('logcat','-d','-s','BobCeiling071:I')
def attempts():return log().count(b'QA_PUBLIC_ENTER')
# Preserve durable native trace even if a later visual assertion fails.
@atexit.register
def save_trace071():
 try:(OUT/'queue071-modes.log').write_bytes(log())
 except Exception:pass
 try:(OUT/'queue071-synthetic-history.json').write_text(json.dumps(history(),ensure_ascii=False),encoding='utf-8')
 except Exception:pass
def marker(text,count=1,timeout=80):
 t=time.monotonic()+timeout
 while time.monotonic()<t:
  if log().count(text.encode())>=count:return
  time.sleep(.25)
 raise AssertionError('missing actual mode/event '+text)
def find_text(q):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text')==q or (n.get('class')=='android.widget.Button' and n.get('text','').casefold()==q.casefold())),None))
def edit(q):return wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==q),None),timeout=10)
def enter(label,value):
 f=wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('content-desc')==label),None));tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
 for i in range(0,len(value),12):adb('shell','input','text',shlex.quote(value[i:i+12].replace(' ','%s')));time.sleep(.25)
 wait_for(lambda r:next((n for n in r.iter('node') if n.get('content-desc')==label and n.get('text')==value),None),timeout=10)
def plan(first):
 tap(node('Narzędzia i ustawienia'));tap(node('Plan lokalny (test)'))
 if first:tap(find_text('Włącz'))
 tap(find_text('Nowy plan'));enter('Cel odczytu',READ);enter('Warunki porównania',CRIT);tap(find_text('Pokaż plan'));node('Odczytać te pliki?');tap(find_text('Uruchom lokalnie'))
def confirmed_prefix():
 x=item('local_goal_pilot070_native_HOLD');assert x is not None and x['payload']['phase']!='done' and any(y['status']=='verified' for y in x['payload']['steps']);assert history()[-1]['role']=='user'
def assert_revoke():
 # Production revocation must remove both proposal and checkpoint; no late result from old read.
 assert item('local_goal_pilot070_native_HOLD') is None
 assert storage().find("string[@name='local_goal_pilot_active070_HOLD']") is None
for p,b in ORIG.items():
 adb('shell','mkdir','-p',DATA);f=OUT/p;f.write_bytes(b);adb('push',str(f),DATA+'/'+p)
adb('shell','am','start','-W','-n',ACT);time.sleep(5)
tap(node('Projekt:'));tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)));tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
adb('logcat','-c')
# Actual independent tools pilot is standard, whilst next typed chat preselected local.
tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie');plan(True);marker('QA_PILOT_FIRST_VERIFIED STANDARD');confirmed_prefix();assert attempts()==0;before_standard=history()
# Busy selector cannot widen or change the pending mode.
tap(node('Ta wiadomość: lokalnie'));node('Zakres nowej wiadomości wybierz po jego zakończeniu.');node('Ta wiadomość: lokalnie')
send_exact(LOCAL);marker('QA_PILOT_CALLBACK old=STANDARD next=LOCAL_ONLY selected=LOCAL_ONLY');node('Ta wiadomość jest lokalna');last_turn('Ta wiadomość jest lokalna',submitted=LOCAL);assert_after_orphan(before_standard,LOCAL);assert attempts()==0;assert_revoke();node('Ta wiadomość: standardowo');capture('queue071-standard-local')
# Forced old local worker: synthetic injection ONLY changes old native worker capture.
# User still sees and queues an explicit STANDARD new chat. Actual queue/revoke/old scoped callback unchanged.
plan(False);marker('QA_PILOT_FIRST_VERIFIED LOCAL_ONLY');confirmed_prefix();before=history();assert attempts()==0;node('Ta wiadomość: standardowo')
send_exact(STD);marker('QA_PILOT_CALLBACK old=LOCAL_ONLY next=STANDARD selected=STANDARD');node('Polecenie czeka. Sprawdź zakres i wyślij ponownie.');edit(STD);assert history()==before;assert_revoke();assert attempts()==0;capture('queue071-held-standard')
# Fresh genuine user send (without changing text): only now one public lower-executor entry.
tap(node('↑'));node('QA transport cut');last_turn('QA transport cut',submitted=STD);assert_after_orphan(before,STD);assert attempts()==1;capture('queue071-fresh-standard')
for p,b in ORIG.items():assert adb('exec-out','cat',DATA+'/'+p)==b
assert b'.gguf' not in adb('shell','run-as',PKG,'ls','files');(OUT/'queue071-modes.log').write_bytes(log())
print('PASS reachable STANDARD pilot→LOCAL correction and forced old LOCAL boundary→retained STANDARD draft→fresh real send exactly once; real read prefix, old checkpoint revoked, sources unchanged')
