import os,time,re,json,struct,hashlib,atexit,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,node,tap,wait_for,capture,dump,OUT
from android_perf_evidence066 import start,check_alive
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';OLD=b'GGUF-old-synthetic-bytes-never-replaced'
def private(*a):return adb('shell','run-as',PKG,*a)
def trace():return adb('logcat','-d','-s','BobStop074:I').decode('utf-8','replace')
def mark(q,count=1,timeout=45):
 t=time.monotonic()+timeout
 while time.monotonic()<t:
  x=trace()
  if x.count(q)>=count:return x
  time.sleep(.2)
 raise AssertionError('missing marker '+q)
def flag(name,value=True):
 if value:private('touch','files/'+name)
 else:private('rm','-f','files/'+name)
def old():assert adb('exec-out','run-as',PKG,'cat','files/model.gguf')==OLD
def children(pid):
 rows=adb('shell','ps','-A','-o','PID,PPID,NAME').decode().splitlines()
 return {r.split()[0] for r in rows if len(r.split())>=3 and r.split()[1]==pid.decode()}
def wait_children(pid,count,timeout=25):
 t=time.monotonic()+timeout
 while time.monotonic()<t:
  check_alive(pid,'explicit-stop-child');c=children(pid)
  if len(c)==count:return c
  time.sleep(.15)
 raise AssertionError('owned child count')
def start_button():tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.Button' and n.get('text')=='Włącz rozmowę' and n.get('enabled')=='true'),None)))
def visible_button(text):
 # Tools preserves old scroll. First look at actual current screen, then
 # bounded upward recovery before descending from the known top region.
 def find():
  return next((x for x in ET.fromstring(dump()).iter('node') if x.get('package')==PKG and x.get('class')=='android.widget.Button' and x.get('text')==text and x.get('enabled')=='true'),None)
 w,h=map(int,adb('shell','wm','size').decode().split()[-1].split('x'))
 for direction,count in (('up',6),('down',25)):
  for _ in range(count):
   x=find()
   if x is not None:return x
   y1,y2=(h//3,h*4//5) if direction=='up' else (h*4//5,h//3)
   adb('shell','input','swipe',str(w//2),str(y1),str(w//2),str(y2),'450');time.sleep(.4)
 raise AssertionError('tools control not visible '+text)
def tool(text):
 tap(node('Narzędzia i ustawienia'));tap(visible_button(text))
def chat():tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('package')==PKG and n.get('text')=='Czat' and n.get('class')=='android.widget.Button'),None)))
def save(name,data):(OUT/name).write_text(json.dumps(data,ensure_ascii=False,sort_keys=True),encoding='utf-8')
def public_snapshot(x):
 return {**{k:v for k,v in x.items() if k!='history'},'history_rows':len(x['history']),'history_sha':hashlib.sha256(json.dumps(x['history'],sort_keys=True).encode()).hexdigest()}
def snapshot():
 listing=set(private('ls','-a','shared_prefs').decode().splitlines())
 assert 'private_agent.xml' in listing and 'private_agent.xml.bak' not in listing
 r=ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'));assert r.tag=='map'
 def val(name,default,tag):
  q=r.find(tag+"[@name='"+name+"']")
  return default if q is None else q.text if tag=='string' else q.get('value')
 return {'selected':val('selected_model',None,'string'),'legacy':val('use7b',None,'boolean'),'registry':json.loads(val('imported_model_registry072','[]','string')),'history':json.loads(val('chat_history','[]','string'))}
@atexit.register
def preserve():
 try:(OUT/'stop074-last-trace.log').write_text(trace(),encoding='utf-8')
 except Exception:pass
 try:save('stop074-last-state.json',public_snapshot(snapshot()))
 except Exception:pass
import shlex,sqlite3,tempfile,io,wave,zlib
from android_controls import last_turn
from fixtures070 import files
DATA="/sdcard/Documents/BobQA"
def wav(rate,channels):
 b=io.BytesIO()
 with wave.open(b,'wb') as w:w.setparams((channels,2,rate,4,'NONE','not compressed'));w.writeframes(struct.pack('<'+'h'*(channels*4),*([0,1,-1,0]*channels)))
 return b.getvalue()
def png(w,h):
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+b'\0'*(w*3))*h))+chunk(b'IEND',b'')
old_fixture=files()
ORIG={'Glos.wav':old_fixture['Mono.wav'],'Widok.png':old_fixture['Logo.png'],'Rejestr.csv':old_fixture['Tabela.csv'],'Echo.wav':wav(16000,2),'Kadr.png':png(600,450),'Wiersze.csv':b'Nazwa,Cena\nA,1\nB,2\nC,3\n'}
def read_and_crit(names):
 a,b,c=names
 return f'Podaj liczbe kanalow {a}, a w {b} rozdzielczosc i liczbe kolumn {c}.',f'Czy te wyniki spelniaja warunki: {a} ma dokladnie 1 kanal i {b} ma dokladnie 400 x 220 i {c} ma dokladnie 2 kolumny?'
def push(p,b):
 f=OUT/p;f.write_bytes(b);adb('push',str(f),DATA+'/'+p)
def find_text(q):
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text')==q or (n.get('class')=='android.widget.Button' and n.get('text','').casefold()==q.casefold())),None))
def menu(label):tool(label)
def enter(label,value):
 for attempt in range(3):
  f=wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('content-desc')==label),None));tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
  for i in range(0,len(value),12):adb('shell','input','text',shlex.quote(value[i:i+12].replace(' ','%s')));time.sleep(.25)
  try:
   wait_for(lambda r:next((n for n in r.iter('node') if n.get('content-desc')==label and n.get('text')==value),None),timeout=10);return
  except Exception:capture('method-input-'+str(attempt))
 raise AssertionError('exact edit field failed')
def plan(names,enabled=True,expect_hint=False):
 menu('Plan lokalny (test)')
 if not enabled:tap(find_text('Włącz'))
 tap(find_text('Nowy plan'));r,c=read_and_crit(names);enter('Cel odczytu',r);enter('Warunki porównania',c);tap(find_text('Pokaż plan'))
 node('Odczytać te pliki?')
 if expect_hint:node('Zapamiętana sprawdzona metoda.')
 else:
  # Read actual shown dialog and ensure no prior-method note.
  from android_controls import dump
  assert 'Zapamiętana sprawdzona metoda.' not in dump()
 return r,c
def run_plan(r,c,expected):tap(find_text('Uruchom lokalnie'));last_turn(expected,submitted=r+'\n'+c)
def db_rows():
 raw=adb('exec-out','run-as',PKG,'cat','no_backup/bob-experience070.sqlite')
 with tempfile.TemporaryDirectory() as td:
  p=Path(td)/'qa.sqlite';p.write_bytes(raw)
  db=sqlite3.connect(p)
  try:
   rows=db.execute('SELECT sealed FROM bob_experience_bank070').fetchall();state=db.execute('SELECT phase FROM experience_device070 WHERE id=1').fetchone()
   return state[0] if state else 'disabled',[json.loads(x[0]) for x in rows]
  finally:db.close()
def methods():menu('Pamięć metod (test)')
def offer():tap(find_text('Zapamiętaj ostatnią sprawdzoną metodę'));node('Zapamiętać tę sprawdzoną metodę?')
def row_label(status):
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').startswith('Metoda ') and n.get('text','').endswith(status)),None))
import hashlib,sys
def prefs():
 raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml')
 root=ET.fromstring(raw);assert root.tag=='map'
 return {x.get('name'):x.text if x.tag=='string' else x.get('value') for x in root if x.get('name')}
def version(n):
 raw=adb('shell','dumpsys','package',PKG).decode()
 assert re.search(r"\bversionCode="+str(n)+r"\b",raw)
def protected_snapshot():
 p=prefs()
 keys=('tree','local_goal_pilot_opt_in070','local_goal_pilot_ever070','local_goal_pilot_active070_HOLD','local_goal_pilot070_native_HOLD','chat_history')
 result={k:p[k] for k in keys};assert result[keys[1]]=='true' and result[keys[2]]=='true'
 return result,db_rows()


private('mkdir','-p','files');flag('qa-stop074');adb('logcat','-c');pid=start();old()
# Actual local goal & protected method, native KeyStore authenticity, no model.
adb('shell','mkdir','-p',DATA)
for p,b in ORIG.items():push(p,b)
# Explicit actual external-storage Documents/BobQA tree. Never grant root,
# Downloads or an unrelated provider. The failed native XML showed the
# Documents row enabled and root USE THIS FOLDER disabled.
DOCS='com.google.android.documentsui'
def folder_title(r,name):
 return next((n for n in r.iter('node') if n.get('package')==DOCS and n.get('resource-id')=='android:id/title' and n.get('text')==name and n.get('enabled')=='true'),None)
def folder_grant(r):
 if not any(n.get('package')==DOCS and n.get('resource-id')==DOCS+':id/breadcrumb_text' and n.get('text')=='BobQA' for n in r.iter('node')):return None
 return next((n for n in r.iter('node') if n.get('package')==DOCS and n.get('resource-id')=='android:id/button1' and n.get('class')=='android.widget.Button' and n.get('text','').upper()=='USE THIS FOLDER' and n.get('enabled')=='true'),None)
tap(node('Projekt:'))
tap(wait_for(lambda r:folder_title(r,'Documents')))
tap(wait_for(lambda r:folder_title(r,'BobQA')))
tap(wait_for(folder_grant))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('package') in (DOCS,'com.google.android.permissioncontroller') and n.get('class')=='android.widget.Button' and n.get('text','').upper()=='ALLOW' and n.get('enabled')=='true'),None)))
node('Projekt: BobQA')
from urllib.parse import urlsplit,unquote
uri=urlsplit(prefs()['tree'])
assert uri.scheme=='content' and uri.netloc=='com.android.externalstorage.documents' and unquote(uri.path)=='/tree/primary:Documents/BobQA' and not uri.query and not uri.fragment
save('project-scope074.json',{'authority':uri.netloc,'document_id':unquote(uri.path).removeprefix('/tree/'),'project_label':'Projekt: BobQA'})
one=('Glos.wav','Widok.png','Rejestr.csv')
r,c=plan(one,enabled=False);run_plan(r,c,'Warunki: 3 spełnionych, 0 niespełnionych.')
methods();node('Włączyć pamięć sprawdzonych metod?');tap(find_text('Włącz pamięć'));node('Pamięć sprawdzonych metod')
offer();tap(find_text('Zapamiętaj'));node('Zapamiętano sprawdzoną metodę.')
protected_before=protected_snapshot();phase,rows=protected_before[1];assert phase=='enabled' and len(rows)==1
rid=rows[0]['payload']['rows'][0]['id'];assert not rows[0]['payload']['rows'][0]['revoked']
before=snapshot();assert len(before['history'])>=2 and before['registry']==[]
def protected_equal():assert protected_snapshot()==protected_before
def protected_hash():
 return {'state_sha':hashlib.sha256(json.dumps(protected_snapshot(),sort_keys=True).encode()).hexdigest(),'history_rows':len(before['history']),'method_count':len(rows),'source_sha':{k:hashlib.sha256(v).hexdigest() for k,v in ORIG.items()}}
protected_equal();save('protected-before.json',protected_hash())
def exact_status(text,timeout=25):
 return wait_for(lambda r:next((n for n in r.iter('node') if n.get('package')==PKG and n.get('text')==text),None),timeout=timeout)
def stable():
 check_alive(pid,'explicit-stop-state');old();assert snapshot()==before;protected_equal()
def spawn_count():return trace().count('QA_SPAWN alive=true')
def phase(name,**kw):
 stable();save(name+'.json',{'pid':pid.decode(),'children':sorted(children(pid)),'selection':public_snapshot(snapshot()),'old_sha':hashlib.sha256(OLD).hexdigest(),**kw})
def gate_on():flag('qa-stop-release074',False);flag('qa-stop-gate074')
def clean_gate():flag('qa-stop-gate074',False);flag('qa-stop-release074',False)
# Actual old local synthetic engine and distinct unrelated synthetic child owned only by QA.
chat();start_button();mark('QA_HEALTH_OK');engine1=next(iter(wait_children(pid,1)));stable()
tool('QA obcy proces start');mark('QA_FOREIGN_START alive=true');both=wait_children(pid,2);foreign=next(iter(both-{engine1}));assert both=={engine1,foreign}
phase('initial074',engine=engine1,foreign=foreign,spawns=spawn_count())
# Actual UI explicit stop remains truthful and usable while the exact live owner waits.
gate_on();tool('Zatrzymaj silnik');mark('QA_STOP_GATE alive=true',1)
assert children(pid)=={engine1,foreign} and spawn_count()==1
chat();exact_status('Zatrzymuję lokalny model…');capture('stop-pending074')
assert 'Silnik zatrzymany. Model zwolniony z RAM-u; wybrany plik zachowany.' not in dump()
tool('Uruchom lokalny silnik');chat();node('Trwa inne zadanie.');assert children(pid)=={engine1,foreign} and spawn_count()==1
phase('pending074',engine=engine1,foreign=foreign,spawns=spawn_count(),busy_start_held=True)
flag('qa-stop-release074');mark('QA_STOP_END alive=false engine=null foreign=true',1)
assert wait_children(pid,1)=={foreign};clean_gate()
exact_status('Silnik zatrzymany. Model zwolniony z RAM-u; wybrany plik zachowany.');capture('stop-confirmed074')
phase('stopped074',foreign=foreign,spawns=spawn_count())
time.sleep(2);assert children(pid)=={foreign} and spawn_count()==1
# New explicit start only, then leave actual owner alive/unready by controlled unconfirmed stop.
start_button();mark('QA_HEALTH_OK',2);engine2=next(iter(wait_children(pid,2)-{foreign}));assert engine2!=engine1
flag('qa-fail-stop074');tool('Zatrzymaj silnik');mark('QA_STOP_UNCONFIRMED alive=true',1)
chat();exact_status('Nie potwierdziłem zwolnienia procesu modelu. Wybrany model pozostaje bez zmian; nie uruchamiam drugiego.')
assert children(pid)=={engine2,foreign} and spawn_count()==2
capture('stop-unconfirmed074');phase('unconfirmed074',engine=engine2,foreign=foreign,spawns=spawn_count())
flag('qa-fail-stop074',False);flag('qa-low074')
# The controlled admission telemetry is low only while the same process is alive.
# Actual old process must vanish before first new admission or spawn.
t0=trace();start_button();mark('QA_HEALTH_OK',3);both=wait_children(pid,2);engine3=next(iter(both-{foreign}));assert engine3 not in (engine1,engine2) and engine2 not in both
after_trace=trace();assert after_trace.startswith(t0);suffix=after_trace[len(t0):];assert 'QA_STOP_END alive=false engine=null foreign=true' in suffix and 'QA_RAM alive=false controlled=5368709120' in suffix and 'QA_RAM alive=true' not in suffix
assert suffix.index('QA_STOP_END alive=false')<suffix.index('QA_RAM alive=false controlled=5368709120')<suffix.index('QA_SPAWN alive=true')
phase('reclaimed074',old_engine=engine2,engine=engine3,foreign=foreign,spawns=spawn_count())
# Repeat actual unconfirmed stop then fresh request; HOME revokes before admission.
flag('qa-fail-stop074');tool('Zatrzymaj silnik');mark('QA_STOP_UNCONFIRMED alive=true',2);flag('qa-fail-stop074',False)
chat();exact_status('Nie potwierdziłem zwolnienia procesu modelu. Wybrany model pozostaje bez zmian; nie uruchamiam drugiego.')
gate_on();start_button();mark('QA_STOP_GATE alive=true',2);assert children(pid)=={engine3,foreign} and spawn_count()==3
previous_stops=trace().count('QA_ONSTOP epoch=');adb('shell','input','keyevent','KEYCODE_HOME');mark('QA_ONSTOP epoch=',previous_stops+1)
assert children(pid)=={engine3,foreign};flag('qa-stop-release074');mark('QA_STOP_END alive=false engine=null foreign=true',3)
assert wait_children(pid,1)=={foreign};clean_gate();flag('qa-low074',False)
adb('shell','am','start','-W','-f','0x20000000','-n',ACT);check_alive(pid,'stale-return')
exact_status('Wybierz model ponownie. Nie uruchomiłem nowego modelu.');capture('stale-held074')
assert spawn_count()==3 and children(pid)=={foreign}
phase('stale074',old_engine=engine3,foreign=foreign,spawns=spawn_count(),home_return=True)
# Explicit new start is required and remains usable. Finish both exact owners.
start_button();mark('QA_HEALTH_OK',4);engine4=next(iter(wait_children(pid,2)-{foreign}));assert engine4 not in (engine1,engine2,engine3)
phase('fresh074',engine=engine4,foreign=foreign,spawns=spawn_count())
tool('Zatrzymaj silnik');mark('QA_STOP_END alive=false engine=null foreign=true',4);assert wait_children(pid,1)=={foreign}
chat();exact_status('Silnik zatrzymany. Model zwolniony z RAM-u; wybrany plik zachowany.')
tool('QA obcy proces stop');mark('QA_FOREIGN_END alive=false');assert wait_children(pid,0)==set()
chat();phase('finished074',spawns=spawn_count(),foreign_reaped=True)
# Existing real KeyStore-authenticated receipt and method still reopen, no duplicates.
menu('Plan lokalny (test)');tap(find_text('Wznów zapisany plan'));node('Lokalny wynik zapisany w rozmowie.');protected_equal()
methods();tap(find_text('Pokaż metody projektu'));assert rid[:12] in row_label('Aktywna').get('text');tap(find_text('Zamknij'));protected_equal()
for p,b in ORIG.items():assert adb('exec-out','cat',DATA+'/'+p)==b
save('protected-after.json',protected_hash());stable()
assert 'QA_UNEXPECTED_TRANSPORT' not in trace()
print('PASS actual Android explicit stop and fresh reclaim, exact foreign owner preserved, stale activation held, protected state unchanged; no inference')
