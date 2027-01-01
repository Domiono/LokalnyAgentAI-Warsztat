"""Real disposable Android UI fixture. Requires installed signed QA build; never a user device."""
import os,time,shlex,json,re,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
assert os.getenv('BOB_PUBLICATION072_QA')=='1'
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
 return adb('logcat','-d','-s','BobPublish072:I').decode('utf-8','replace')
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
 try:(OUT/'publication072-last-trace.log').write_text(trace(),encoding='utf-8')
 except Exception:pass
 try:(OUT/'publication072-last-history.json').write_text(json.dumps(history(),ensure_ascii=False),encoding='utf-8')
 except Exception:pass
def mark(q,timeout=60):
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
 row=wait_checkpoint(lambda x:x['phase']=='done')
 mark('QA_READY');h=history();assert h[-1]['role']=='user'
 assert trace().count('QA_SOURCE_READ')==9
 return row,h
def restore(name):
 adb('push',str(OUT/name),DATA+'/'+name);assert adb('exec-out','cat',DATA+'/'+name)==ORIG[name]
def check_held(row,h,name,proof):
 rows=mark('QA_HELD');assert 'QA_IDENTITY '+proof in rows and 'QA_COMMITTED' not in rows
 assert item('local_goal_pilot070_native_HOLD')['payload']==row and history()==h
 assert rows.count('QA_SOURCE_READ')==9
 capture(name+'-held');save_envelope(name+'-held.json',row)
 (OUT/(name+'-held.log')).write_text(rows,encoding='utf-8')
 (OUT/(name+'-held-history.json')).write_text(json.dumps(h,ensure_ascii=False),encoding='utf-8')
 restore('Logo.png');adb('logcat','-c')
 pilot_menu();tap(find_text('Wznów zapisany plan'));mark('QA_COMMITTED')
 last_turn(ACTIVITY_RESULT,submitted=READ+'\n'+CRIT)
 after=history();assert after[:-1]==h and after[-1]['anchor']['receipt_sha']==hashlib.sha256(json.dumps(row,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
 assert trace().count('QA_SOURCE_READ')==0 and trace().count('QA_IDENTITY equal')==3
 (OUT/(name+'-resume.log')).write_text(trace(),encoding='utf-8')
 capture(name+'-resumed');save_envelope(name+'-resumed.json',row)
 (OUT/(name+'-resumed-history.json')).write_text(json.dumps(after,ensure_ascii=False),encoding='utf-8')
adb('shell','mkdir','-p',DATA)
for p,b in ORIG.items():
 f=OUT/p;f.write_bytes(b);adb('push',str(f),DATA+'/'+p)
adb('shell','am','start','-W','-n',ACT);time.sleep(5)
tap(node('Projekt:'));tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
adb('logcat','-c')
# Actual selected SAF file disappears AFTER complete signed proof, before UI.
row,h=begin(True);save_envelope('publication072-delete-before.json',row);adb('shell','rm',DATA+'/Logo.png')
assert adb('shell','test','!','-e',DATA+'/Logo.png') is not None
check_held(row,h,'publication072-delete','missing')
# Provider-visible replacement of same name: valid small different PNG, different size/mtime.
# URI can remain path-derived; size/mtime must actually differ as observed by app.
adb('logcat','-c');row,h=begin(False);save_envelope('publication072-rebound-before.json',row)
import zlib,struct
def chunk(tag,body):return struct.pack('>I',len(body))+tag+body+struct.pack('>I',zlib.crc32(tag+body)&0xffffffff)
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b'\x00\xff\x00\x00'))+chunk(b'IEND',b'')
assert len(png)!=len(ORIG['Logo.png']);replacement=OUT/'rebound.png';replacement.write_bytes(png)
adb('push',str(replacement),DATA+'/Logo.png');assert adb('exec-out','cat',DATA+'/Logo.png')==png
check_held(row,h,'publication072-rebound','changed')
# Queue arrives only AFTER completed worker proof; rapid HOME/return must invalidate delivery.
adb('logcat','-c');tap(node('Ta wiadomość: standardowo'));node('Ta wiadomość: lokalnie')
row,h=begin(False);save_envelope('publication072-queue-before.json',row);pid=adb('shell','pidof',PKG).strip()
send_exact(DRAFT);assert history()==h and item('local_goal_pilot070_native_HOLD') is None
adb('shell','input','keyevent','KEYCODE_HOME');mark('QA_STOP');adb('shell','am','start','-W','-f','0x20000000','-n',ACT);mark('QA_START')
assert adb('shell','pidof',PKG).strip()==pid and pid
rows=mark('QA_CALLBACK current=false queued=true')
keys=['QA_READY','QA_STOP','QA_START','QA_CALLBACK current=false queued=true'];pos=[];owners=[]
for key in keys:
 start=pos[-1]+1 if pos else 0;i=rows.index(key,start);pos.append(i)
 owners.append(re.search(r'owner=([a-f0-9]{32})',rows[i:].splitlines()[0]).group(1))
assert len(set(owners))==1 and pos==sorted(pos)
(OUT/'publication072-queue-owner.json').write_text(json.dumps({'pid_before':int(pid),'pid_after':int(pid),'owner':owners[0],'marker_order':pos,'current':False,'queued':True}),encoding='utf-8')

node('Polecenie czeka. Sprawdź zakres i wyślij ponownie.')
wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==DRAFT),None))
assert 'QA_COMMITTED' not in rows and 'QA_IDENTITY' not in rows and rows.count('QA_SOURCE_READ')==9 and history()==h
capture('publication072-queue-held');(OUT/'publication072-queue-held.log').write_text(rows,encoding='utf-8')
(OUT/'publication072-queue-held-history.json').write_text(json.dumps(h,ensure_ascii=False),encoding='utf-8')
tap(node('↑'));last_turn('= 16',submitted=DRAFT);after=history()
assert after[:len(h)]==h and len(after)==len(h)+3 and after[len(h)]==ORPHAN and after[-2]['content']==DRAFT and after[-2]['role']=='user'
assert item('local_goal_pilot070_native_HOLD') is None
capture('publication072-queue-fresh');(OUT/'publication072-queue-fresh-history.json').write_text(json.dumps(after,ensure_ascii=False),encoding='utf-8')
for p,b in ORIG.items():assert adb('exec-out','cat',DATA+'/'+p)==b
print('PASS actual Android SAF deletion and provider-visible replacement held after signed proof, exact restore/resume without reread; queued owner revoked, explicit fresh send only; original files restored')
