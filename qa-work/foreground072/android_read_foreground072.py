"""Real disposable Android UI fixture. Requires installed signed QA build; never a user device."""
import os,time,shlex,json,re,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
mode=os.environ['BOB_READ_FOREGROUND071_MODE'];assert mode=='gated'
from android_input065 import send_exact
import atexit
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
def save_envelope(name,expected):
 e=item('local_goal_pilot070_native_HOLD')
 assert set(e)=={'format','payload','mac'} and e['format']=='bob-checkpoint-auth/1' and re.fullmatch('[a-f0-9]{64}',e['mac']) and e['payload']==expected
 (OUT/name).write_text(json.dumps(e,ensure_ascii=False),encoding='utf-8')
def trace():
 return adb('logcat','-d','-s','BobReadForeground071:I').decode('utf-8','replace')
def starts(rows):return re.findall(r'QA_STEP (s[1-6]) started ([0-9]+)',rows)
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

ACTIVITY_RESULT='Warunki: 2 spełnionych, 1 niespełnionych.'
DRAFT='Oblicz 10+2*3'
ORPHAN={'role':'assistant','content':'Poprzednie zadanie nie ma zapisanej odpowiedzi. Nie potwierdzam jego wykonania.','anchor':{'kind':'interrupted_generation'}}
@atexit.register
def preserve():
 try:(OUT/'foreground072-trace-final.log').write_text(trace(),encoding='utf-8')
 except Exception:pass
 try:(OUT/'foreground072-history-final.json').write_text(json.dumps(history(),ensure_ascii=False),encoding='utf-8')
 except Exception:pass
def mark(q,timeout=40):
 t=time.monotonic()+timeout
 while time.monotonic()<t:
  x=trace()
  if q in x:return x
  time.sleep(.15)
 raise AssertionError('missing marker: '+q)
def begin(first):
 pilot_menu()
 if first:tap(find_text('Włącz'))
 tap(find_text('Nowy plan'));enter('Cel odczytu',READ);enter('Warunki porównania',CRIT);tap(find_text('Pokaż plan'))
 node('Odczytać te pliki?');tap(find_text('Uruchom lokalnie'))
 row=wait_checkpoint(lambda x:x['phase']!='done' and x['steps'][0]['status']=='verified')
 assert row['steps'][1]['attempts']==0
 mark('QA_DELAY_BEGIN');h=history();assert h[-1]['role']=='user'
 return row,h
def same_owner_order(rows,keys):
 pos=[];owners=[]
 for key in keys:
  start=pos[-1]+1 if pos else 0
  i=rows.index(key,start);pos.append(i)
  owners.append(re.search(r'owner=([a-f0-9]{32})',rows[i:].splitlines()[0]).group(1))
 assert len(set(owners))==1 and pos==sorted(pos)
 return owners[0]
adb('shell','mkdir','-p',DATA)
for p,b in ORIG.items():
 f=OUT/p;f.write_bytes(b);adb('push',str(f),DATA+'/'+p)
adb('shell','am','start','-W','-n',ACT);time.sleep(5)
tap(node('Projekt:'));tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
adb('logcat','-c')
# Genuine visible explicit cancellation independently of background, then resume.
first,h=begin(True);save_envelope('foreground072-cancel-before.json',first)
tap(node('Przerwij odczyt'))
paused=wait_checkpoint(lambda x:x['phase']=='paused')
save_envelope('foreground072-cancel-paused.json',paused)
assert paused['steps'][0]==first['steps'][0] and all(x['status']=='ready' and x['attempts']==0 for x in paused['steps'][1:]) and history()==h
mark('current=true queued=false')
assert starts(trace())==[('s1','1')]
time.sleep(1);assert history()==h and item('local_goal_pilot070_native_HOLD')['payload']==paused
pilot_menu();tap(find_text('Wznów zapisany plan'))
complete=wait_checkpoint(lambda x:x['phase']=='done')
last_turn(ACTIVITY_RESULT,submitted=READ+'\n'+CRIT)
assert all(x['status']=='verified' for x in complete['steps']) and complete['steps'][0]==first['steps'][0]
assert starts(trace())==[('s'+str(i),'1') for i in range(1,7)]
final=history();assert final[:-1]==h and final[-1]['anchor']['kind']=='local_read_pilot070'
assert final[-1]['anchor']['receipt_sha']==hashlib.sha256(json.dumps(complete,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
save_envelope('foreground072-cancel-final.json',complete)
(OUT/'foreground072-cancel-trace.log').write_text(trace(),encoding='utf-8')
(OUT/'foreground072-cancel-history.json').write_text(json.dumps(final,ensure_ascii=False),encoding='utf-8')
# Real user-local draft queued while native worker still owns a verified prefix.
# A same-Activity HOME/return revokes the generation before the callback.
adb('logcat','-c')
tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie')
first,h=begin(False);save_envelope('foreground072-queue-before.json',first)
pid=adb('shell','pidof',PKG).strip();assert re.fullmatch(rb'[0-9]+',pid)
send_exact(DRAFT);mark('QA_QUEUED')
assert history()==h
assert item('local_goal_pilot070_native_HOLD') is None
adb('shell','input','keyevent','KEYCODE_HOME');mark('QA_STOP')
adb('shell','am','start','-W','-f','0x20000000','-n',ACT);mark('QA_START')
assert adb('shell','pidof',PKG).strip()==pid
rows=mark('current=false queued=true')
owner=same_owner_order(rows,['QA_DELAY_BEGIN','QA_QUEUED','QA_STOP','QA_START','QA_DELAY_END','QA_CALLBACK'])
node('Polecenie czeka. Sprawdź zakres i wyślij ponownie.')
wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==DRAFT),None))
assert history()==h and starts(rows)==[('s1','1')]
assert item('local_goal_pilot070_native_HOLD') is None and storage().find("string[@name='local_goal_pilot_active070_HOLD']") is None
capture('foreground072-held-draft')
time.sleep(1);assert history()==h
(OUT/'foreground072-queue-held-history.json').write_text(json.dumps(h,ensure_ascii=False),encoding='utf-8')
(OUT/'foreground072-queue-held-trace.log').write_text(rows,encoding='utf-8')
(OUT/'foreground072-queue-owner.json').write_text(json.dumps({'pid_before':int(pid),'pid_after':int(pid),'owner':owner,'scope':'LOCAL_ONLY','callback_current':False,'queued':True}),encoding='utf-8')
# No fresh text change: explicit user resend only, one new turn.
tap(node('↑'));last_turn('= 16',submitted=DRAFT)
after=history();assert len(after)==len(h)+3 and after[:len(h)]==h and after[len(h)]==ORPHAN
assert after[-2]['role']=='user' and after[-2]['content']==DRAFT and after[-1]['role']=='assistant'
assert sum(x.get('role')=='user' and x.get('content')==DRAFT for x in after)==sum(x.get('role')=='user' and x.get('content')==DRAFT for x in h)+1
assert starts(trace())==[('s1','1')] and item('local_goal_pilot070_native_HOLD') is None
for p,b in ORIG.items():assert adb('exec-out','cat',DATA+'/'+p)==b
capture('foreground072-fresh-send')
print('PASS actual Android visible cancel, authenticated prefix and exact explicit resume; stale same-owner queued local draft retained after HOME/return, no replay, explicit fresh send exactly once, originals unchanged')
