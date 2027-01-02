"""Actual disposable Android SAF picker, normal synthetic child, no model weights/inference."""
import os,time,re,json,struct,hashlib,atexit,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,node,tap,wait_for,capture,dump,OUT
from android_perf_evidence066 import start,check_alive
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';OLD=b'GGUF-old-synthetic-bytes-never-replaced'
def private(*a):return adb('shell','run-as',PKG,*a)
def trace():return adb('logcat','-d','-s','BobImport072:I').decode('utf-8','replace')
def mark(q,count=1,timeout=45):
 t=time.monotonic()+timeout
 while time.monotonic()<t:
  x=trace()
  if x.count(q)>=count:return x
  time.sleep(.2)
 raise AssertionError('missing import marker '+q)
def snapshot():
 # Protected UI seeded a real preferences map before any test comparison.
 listing=set(private('ls','-a','shared_prefs').decode().splitlines())
 assert 'private_agent.xml' in listing and 'private_agent.xml.bak' not in listing
 r=ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'));assert r.tag=='map'
 def val(name,default,tag):
  q=r.find(tag+"[@name='"+name+"']")
  return default if q is None else q.text if tag=='string' else q.get('value')
 return {'selected':val('selected_model',None,'string'),'legacy':val('use7b',None,'boolean'),'registry':json.loads(val('imported_model_registry072','[]','string')),'history':json.loads(val('chat_history','[]','string'))}
def old():assert adb('exec-out','run-as',PKG,'cat','files/model.gguf')==OLD
def candidates():
 return sorted(n for n in private('ls','-a','files').decode().splitlines() if re.fullmatch(r'(?:imported-[a-f0-9]{32}\.gguf|\.import-[a-f0-9]{32}\.part)',n))
def child(pid):
 p=pid.decode();rows=adb('shell','ps','-A','-o','PID,PPID,NAME').decode().splitlines()
 kids=[r.split()[0] for r in rows if len(r.split())>=3 and r.split()[1]==p];assert len(kids)<=1;return kids[0] if kids else None
def wait_child(pid,want,timeout=20):
 t=time.monotonic()+timeout
 while time.monotonic()<t:
  check_alive(pid,'import-child');c=child(pid)
  if (c is not None)==want:return c
  time.sleep(.15)
 raise AssertionError('owned child state')
def start_button():tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.Button' and n.get('text')=='Włącz rozmowę' and n.get('enabled')=='true'),None)))
def visible(text):
 for _ in range(25):
  x=next((x for x in ET.fromstring(dump()).iter('node') if text in x.get('text','')),None)
  if x is not None:return x
  w,h=map(int,adb('shell','wm','size').decode().split()[-1].split('x'));adb('shell','input','swipe',str(w//2),str(h*4//5),str(w//2),str(h//3),'450');time.sleep(.4)
 raise AssertionError('tools control not visible '+text)
def choose(name):
 tap(node('Narzędzia i ustawienia'));tap(visible('Importuj własny model GGUF'))
 def first(r):
  for n in r.iter('node'):
   if 'documentsui' in n.get('package','') and n.get('text')==name and n.get('resource-id')=='android:id/title':return ('file',n)
   if 'documentsui' in n.get('package','') and n.get('content-desc') in ('Show roots','Open navigation drawer'):return ('roots',n)
 mode,n=wait_for(first)
 if mode=='roots':tap(n);tap(node('Downloads'));tap(wait_for(lambda r:next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('text')==name and n.get('resource-id')=='android:id/title'),None)))
 else:tap(n)
 node('Importować własny GGUF?')
 tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('package')==PKG and n.get('resource-id')=='android:id/button1' and n.get('text','').casefold()=='importuj' and n.get('enabled')=='true'),None)))
def header(size):return b'GGUF'+struct.pack('<IQQ',3,1,0)+b'\0'*(size-24)
FILES={'qa-bad072.gguf':b'GGUF','qa-good072.gguf':header(128),'qa-large072.gguf':header(2*1024*1024)}
def install_files():
 for name,b in FILES.items():
  p=OUT/name;p.write_bytes(b);adb('push',str(p),'/sdcard/Download/'+name);adb('shell','am','broadcast','-a','android.intent.action.MEDIA_SCANNER_SCAN_FILE','-d','file:///sdcard/Download/'+name)
def original_files():
 for name,b in FILES.items():assert adb('exec-out','cat','/sdcard/Download/'+name)==b
def public_snapshot(x):
 return {**{k:v for k,v in x.items() if k!='history'},'history_rows':len(x['history']),'history_sha':hashlib.sha256(json.dumps(x['history'],sort_keys=True).encode()).hexdigest()}
def save(name,data):(OUT/name).write_text(json.dumps(data,ensure_ascii=False,sort_keys=True),encoding='utf-8')
def init():
 private('mkdir','-p','files');private('touch','files/qa-import072');adb('logcat','-c');return start()
def stop_idle(pid):
 adb('shell','input','keyevent','KEYCODE_HOME');wait_child(pid,False,timeout=45);mark('QA_IDLE_RELEASE engine=null')
 adb('shell','am','start','-W','-f','0x20000000','-n',ACT);check_alive(pid,'idle-return')
def restart():
 adb('shell','am','force-stop',PKG);return start()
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
def menu(label):tap(node('Narzędzia i ustawienia'));tap(node(label))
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

@atexit.register
def preserve():
 try:(OUT/'import072-last-trace.log').write_text(trace(),encoding='utf-8')
 except Exception:pass
 try:save('import072-last-state.json',public_snapshot(snapshot()))
 except Exception:pass
install_files();pid=init();old();assert candidates()==[]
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
# Real healthy old synthetic process stays resident during invalid/cancelled copy.
private('touch','files/qa-import-ready072');start_button();mark('QA_HEALTH_OK');oldchild=wait_child(pid,True);node('Model działa lokalnie.')
choose('qa-bad072.gguf');mark('QA_IMPORT_FINISHED selected=false',1);old();assert snapshot()==before and candidates()==[] and child(pid)==oldchild;protected_equal()
capture('import072-invalid-held');invalid_child=child(pid)
private('touch','files/qa-import-hold-copy072');choose('qa-large072.gguf');mark('QA_COPY_FIRST')
tap(node('Przerwij import/ładowanie modelu'));mark('QA_IMPORT_FINISHED selected=false',2)
node('Import lub ładowanie przerwane.');old();assert snapshot()==before and candidates()==[] and child(pid)==oldchild;protected_equal()
private('rm','-f','files/qa-import-hold-copy072');capture('import072-copy-cancelled');cancel_child=child(pid)
# Complete staged candidate but actual normal child never reports synthetic-ready.
private('rm','-f','files/qa-import-ready072');private('touch','files/qa-import-fail-health072')
choose('qa-good072.gguf');mark('QA_SPAWN alive=true imported=true');mark('QA_IMPORT_FINISHED selected=false',3);wait_child(pid,False)
old();assert snapshot()==before and candidates()==[];protected_equal()
mark('QA_LABEL_ROLLBACK current=model.gguf selected=false');mark('QA_LABEL_RESUMED current=model.gguf captured=imported-');mark('QA_LABEL_RENDER Model: Importowany GGUF ')
check_alive(pid,'actual-worker-label-rollback')
label=wait_for(lambda r:next((n for n in r.iter('node') if n.get('package')==PKG and n.get('text')=='Model: Qwen Coder 3B (tylko badania/testy) · zapisany · Zmień'),None)).get('text')
save('race074.json',{'same_pid':pid.decode(),'current_label':label,'old_sha':hashlib.sha256(OLD).hexdigest()})
private('rm','-f','files/qa-import-fail-health072');capture('import072-health-held');save('import072-child-proof.json',{'old_child':oldchild,'after_invalid':invalid_child,'after_copy_cancel':cancel_child,'after_health_failure':child(pid),'old_bytes_retained':True})
private('touch','files/qa-import-ready072');start_button();mark('QA_HEALTH_OK',2)
restored_child=wait_child(pid,True);assert restored_child!=oldchild
check_alive(pid,'old-model-explicit-restart');assert snapshot()==before;old();protected_equal()
save('restored-old074.json',{'child':restored_child,'pid':pid.decode(),'old_sha':hashlib.sha256(OLD).hexdigest(),'selection':public_snapshot(snapshot())})

# Ready child is decisive; atomic selected+registry pointer must name exact new bytes.
private('touch','files/qa-import-ready072');choose('qa-good072.gguf');mark('QA_IMPORT_FINISHED selected=true',1)
node('Importowany model gotowy.');wait_child(pid,True);after=snapshot();name=after['selected']
assert re.fullmatch(r'imported-[a-f0-9]{32}\.gguf',name) and after['registry']==[name+':128:'+hashlib.sha256(FILES['qa-good072.gguf']).hexdigest()] and after['history']==before['history']
assert adb('exec-out','run-as',PKG,'cat','files/'+name)==FILES['qa-good072.gguf'];old();assert candidates()==[name]
save('import072-before.json',public_snapshot(before));save('import072-selected.json',public_snapshot(after));capture('import072-selected')
stop_idle(pid);trace1=trace();assert 'QA_UNEXPECTED_TRANSPORT' not in trace1
(OUT/'import072-first-trace.log').write_text(trace1,encoding='utf-8')
# Real restart with exact registered pointer; no automatic health/spawn. Explicit ready still possible.
adb('logcat','-c');pid=restart();assert snapshot()==after and child(pid) is None and 'QA_SPAWN' not in trace();node('Importowany GGUF');old()
start_button();mark('QA_HEALTH_OK');wait_child(pid,True);stop_idle(pid)

protected_equal()
menu('Plan lokalny (test)');tap(find_text('Wznów zapisany plan'));node('Lokalny wynik zapisany w rozmowie.');protected_equal()
methods();tap(find_text('Pokaż metody projektu'));assert rid[:12] in row_label('Aktywna').get('text');tap(find_text('Zamknij'));protected_equal()
for p,b in ORIG.items():assert adb('exec-out','cat',DATA+'/'+p)==b
original_files()
save('protected-after.json',protected_hash())
assert 'QA_UNEXPECTED_TRANSPORT' not in trace()
print('PASS actual Android selection label overlap rollback and old model/receipt/method preserved; no inference')
