"""Real disposable Android UI fixture. Requires installed signed QA build; never a user device."""
import os,time,shlex,json,re,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
mode=os.environ['BOB_READ_FOREGROUND071_MODE'];assert mode in ('baseline','gated')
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
assert os.getenv('BOB_READ_FOREGROUND071_QA')=='1'
def marker_after(mark,prior=None,timeout=12):
 until=time.monotonic()+timeout
 while time.monotonic()<until:
  rows=adb('logcat','-d','-s','BobReadForeground071:I').decode('utf-8','replace').splitlines()
  start=next((i for i,l in enumerate(rows) if 'QA_DELAY_BEGIN' in l),None)
  if start is not None:
   if prior is not None:
    start=next((i for i in range(start,len(rows)) if prior in rows[i]),None)
   if start is not None and any(mark in l for l in rows[start:]):return
  time.sleep(.15)
 raise AssertionError('missing lifecycle marker '+mark)
before=wait_checkpoint(lambda x:x['phase']!='done' and x['steps'][0]['status']=='verified')
assert before['steps'][1]['attempts']==0
save_envelope('read-foreground071-before-envelope.json',before)
h_before=history();assert h_before[-1]['role']=='user'
pid=adb('shell','pidof',PKG).strip();assert pid and re.fullmatch(rb'[0-9]+',pid)
marker_after('QA_DELAY_BEGIN')
adb('shell','input','keyevent','KEYCODE_HOME')
marker_after('QA_STOP','QA_DELAY_BEGIN')
adb('shell','am','start','-W','-f','0x20000000','-n',ACT)
marker_after('QA_START','QA_STOP')
pid_after=adb('shell','pidof',PKG).strip();assert pid_after==pid
marker_after('QA_DELAY_END','QA_START',timeout=22)
markers=adb('logcat','-d','-s','BobReadForeground071:I').decode('utf-8','replace')
(OUT/'read-foreground071-lifecycle.log').write_text(markers,encoding='utf-8')
# Real stopped/start callbacks occurred while the worker was still inside the
# already-verified event delimiter. Explicitly require ordering, not timestamps.
begin=markers.index('QA_DELAY_BEGIN');stop=markers.index('QA_STOP',begin);start=markers.index('QA_START',stop);end=markers.index('QA_DELAY_END',begin)
assert begin<stop<start<end
owners=[re.match(r'QA_(?:DELAY_BEGIN|STOP|START|DELAY_END) owner=([a-f0-9]{32})',markers[z:]).group(1) for z in (begin,stop,start,end)]
assert len(set(owners))==1
(OUT/'read-foreground071-lifecycle-proof.json').write_text(json.dumps({'mode':mode,'pid_before':int(pid),'pid_after':int(pid_after),'marker_order':[begin,stop,start,end],'same_activity_owner':owners[0]},sort_keys=True),encoding='utf-8')
if mode=='gated':
 paused=wait_checkpoint(lambda x:x['phase']=='paused')
 assert paused['steps'][0]==before['steps'][0] and paused['steps'][1]['attempts']==0
 assert all(x['status']=='ready' and x['attempts']==0 for x in paused['steps'][1:])
 assert history()==h_before
 save_envelope('read-foreground071-paused-envelope.json',paused)
 wait_for(lambda r:next((n for n in r.iter('node') if 'Wstrzymano. Potwierdzone kroki: 1/6.' in n.get('text','')),None))
 capture('read-foreground071-paused')
 time.sleep(1);assert item('local_goal_pilot070_native_HOLD')['payload']==paused and history()==h_before
 pilot_menu();tap(find_text('Wznów zapisany plan'))
else:
 # Baseline must genuinely miss this same lifecycle edge, not get credit for pause.
 row=wait_checkpoint(lambda x:x['phase']=='done')
 assert row['steps'][0]==before['steps'][0]
 print('PASS baseline actual original foreground race: automatically continued after stop/start',flush=True)
row=wait_checkpoint(lambda x:x['phase']=='done')
assert all(s['status']=='verified' for s in row['steps'])
assert row['steps'][0]==before['steps'][0]
save_envelope('read-foreground071-final-envelope.json',row)
last_turn('Warunki: 2 spełnionych, 1 niespełnionych.',submitted=READ+'\n'+CRIT)
h=history();assert h[:-1]==h_before and h[-1]['anchor']['kind']=='local_read_pilot070' and h[-1]['anchor']['status']=='verified'
assert h[-1]['anchor']['receipt_sha']==hashlib.sha256(json.dumps(row,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
completed_trace=trace();assert starts(completed_trace)==[('s'+str(i),'1') for i in range(1,7)]
if mode=='gated':assert starts(markers)==[('s1','1')]
(OUT/'read-foreground071-result-history.json').write_text(json.dumps(h,ensure_ascii=False),encoding='utf-8')
(OUT/'read-foreground071-completed-trace.log').write_text(completed_trace,encoding='utf-8')

capture('pilot070-result')
adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);time.sleep(5)
pilot_menu();tap(find_text('Wznów zapisany plan'));node('Lokalny wynik zapisany');assert history()==h
assert starts(trace())==starts(completed_trace)
save_envelope('read-foreground071-reopened-envelope.json',row)
(OUT/'read-foreground071-reopened-trace.log').write_text(trace(),encoding='utf-8')
for p,b in ORIG.items():assert adb('exec-out','cat',DATA+'/'+p)==b
print(('PASS actual Android gated foreground stop/start while verified worker delayed, same PID, exact pause prefix/no auto read or publication, explicit resume/no duplicate after restart, original files unchanged' if mode=='gated' else 'PASS actual Android baseline same PID, original automatic continuation reproduced, exact final receipt and no duplicate on explicit restart, originals unchanged'),flush=True)
