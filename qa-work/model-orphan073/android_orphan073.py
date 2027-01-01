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
def pref_xml(allow_absent=False):
 # A fresh default-profile start or invalid prejournal input need not write
 # any preferences. Missing is allowed only at these explicit no-write phases.
 # Directory proof must succeed; an empty/merged shell error is never absence.
 def entries(path=None):
  raw=private('ls','-a',*([path] if path else [])).decode('utf-8','strict')
  names=set(raw.split());assert {'.','..'}<=names and not any('ls:' in n or 'Permission' in n for n in names),'unconfirmed preference directory listing'
  return names
 root=entries();assert 'files' in root,'app-private root not verified'
 names=entries('shared_prefs') if 'shared_prefs' in root else set()
 assert 'private_agent.xml.bak' not in names and 'private_agent.xml.tmp' not in names,'ambiguous preference backup/temporary file'
 if 'private_agent.xml' not in names:
  print('QA_PREF_XML directory='+('present' if 'shared_prefs' in root else 'absent')+' file=absent backup=absent fresh='+str(allow_absent).lower(),flush=True)
  assert allow_absent,'preferences unexpectedly absent after required journal write';return None
 print('QA_PREF_XML directory=present file=present backup=absent',flush=True)
 r=ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'));assert r.tag=='map' and all(n.get('name') for n in r),'invalid preferences root'
 keys=[n.get('name') for n in r];assert len(keys)==len(set(keys)),'duplicate preference entries'
 return r
def snapshot(allow_absent=False):
 r=pref_xml(allow_absent)
 if r is None:return {'selected':None,'legacy':None,'registry':[],'history':[]}
 def val(name,default,tag):
  q=next((x for x in r if x.get('name')==name),None)
  if q is None:return default
  assert q.tag==tag,'wrong preference type';return q.text if tag=='string' else q.get('value')
 return {'selected':val('selected_model',None,'string'),'legacy':val('use7b',None,'boolean'),'registry':json.loads(val('imported_model_registry072','[]','string')),'history':json.loads(val('chat_history','[]','string'))}
def journal(allow_absent=False):
 r=pref_xml(allow_absent)
 if r is None:return None
 q=next((x for x in r if x.get('name')=='model_import_journal073'),None)
 if q is None:return None
 assert q.tag=='string' and q.text,'invalid journal entry';return q.text
def digest_journal():
 q=journal();assert q is not None
 return hashlib.sha256(q.encode('ascii')).hexdigest()
def chat():
 # Top-level chat button (not a synthetic route).
 try:tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('package')==PKG and n.get('text')=='Czat' and n.get('class')=='android.widget.Button'),None)))
 except Exception:
  # Some tools layout retains a top Czat control with another widget class.
  tap(node('Czat'))
def review():
 chat();tap(node('Narzędzia i ustawienia'));tap(visible('Sprawdź niedokończony import GGUF'))
def confirm(label):
 tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('package')==PKG and n.get('resource-id') in ('android:id/button1','android:id/button2') and n.get('text','').casefold()==label.casefold() and n.get('enabled')=='true'),None)))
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
FILES={'qa-bad072.gguf':b'GGUF','qa-good072.gguf':header(128),'qa-large072.gguf':header(10*1024*1024)}
def install_files():
 for name,b in FILES.items():
  p=OUT/name;p.write_bytes(b);adb('push',str(p),'/sdcard/Download/'+name);adb('shell','am','broadcast','-a','android.intent.action.MEDIA_SCANNER_SCAN_FILE','-d','file:///sdcard/Download/'+name)
def original_files():
 for name,b in FILES.items():assert adb('exec-out','cat','/sdcard/Download/'+name)==b
def save(name,data):(OUT/name).write_text(json.dumps(data,ensure_ascii=False,sort_keys=True),encoding='utf-8')
def init():
 private('mkdir','-p','files');private('touch','files/qa-import072');adb('logcat','-c');return start()
def stop_idle(pid):
 adb('shell','input','keyevent','KEYCODE_HOME');wait_child(pid,False,timeout=45);mark('QA_IDLE_RELEASE engine=null')
 adb('shell','am','start','-W','-f','0x20000000','-n',ACT);check_alive(pid,'idle-return')
def restart():
 adb('shell','am','force-stop',PKG);return start()
fresh_no_write=True
@atexit.register
def preserve():
 try:(OUT/'import072-last-trace.log').write_text(trace(),encoding='utf-8')
 except Exception:pass
 try:save('import072-last-state.json',snapshot(allow_absent=fresh_no_write))
 except Exception:pass
install_files();pid=init();before=snapshot(allow_absent=True);old();assert before['history']==[] and candidates()==[]
# Real healthy old synthetic process stays resident during invalid/cancelled copy.
private('touch','files/qa-import-ready072');start_button();mark('QA_HEALTH_OK');oldchild=wait_child(pid,True);node('Model działa lokalnie.')
choose('qa-bad072.gguf');mark('QA_IMPORT_FINISHED selected=false',1);old();assert snapshot(allow_absent=True)==before and candidates()==[] and child(pid)==oldchild
assert journal(allow_absent=True) is None;capture('import072-invalid-held');invalid_child=child(pid)
fresh_no_write=False
private('touch','files/qa-import-hold-copy072');choose('qa-large072.gguf');mark('QA_COPY_FIRST')
tap(node('Przerwij import/ładowanie modelu'));mark('QA_IMPORT_FINISHED selected=false',2)
node('Import lub ładowanie przerwane.');old();assert snapshot()==before and candidates()==[] and child(pid)==oldchild
assert journal() is None;private('rm','-f','files/qa-import-hold-copy072');capture('import072-copy-cancelled');cancel_child=child(pid)
# Complete staged candidate but actual normal child never reports synthetic-ready.
private('rm','-f','files/qa-import-ready072');private('touch','files/qa-import-fail-health072')
choose('qa-good072.gguf');mark('QA_SPAWN alive=true imported=true');mark('QA_IMPORT_FINISHED selected=false',3);wait_child(pid,False)
old();assert snapshot()==before and candidates()==[] and journal() is None;private('rm','-f','files/qa-import-fail-health072');capture('import072-health-held');save('import072-child-proof.json',{'old_child':oldchild,'after_invalid':invalid_child,'after_copy_cancel':cancel_child,'after_health_failure':child(pid),'old_bytes_retained':True})
# Ready child is decisive; atomic selected+registry pointer must name exact new bytes.
private('touch','files/qa-import-ready072');choose('qa-good072.gguf');mark('QA_IMPORT_FINISHED selected=true',1)
node('Importowany model gotowy.');wait_child(pid,True);after=snapshot();name=after['selected']
assert re.fullmatch(r'imported-[a-f0-9]{32}\.gguf',name) and after['registry']==[name+':128:'+hashlib.sha256(FILES['qa-good072.gguf']).hexdigest()] and after['history']==[]
assert adb('exec-out','run-as',PKG,'cat','files/'+name)==FILES['qa-good072.gguf'];old();assert candidates()==[name] and journal() is None
save('import072-before.json',before);save('import072-selected.json',after);capture('import072-selected')
stop_idle(pid);trace1=trace();assert 'QA_UNEXPECTED_TRANSPORT' not in trace1
(OUT/'import072-first-trace.log').write_text(trace1,encoding='utf-8')
# Real restart with exact registered pointer; no automatic health/spawn. Explicit ready still possible.
adb('logcat','-c');pid=restart();assert snapshot()==after and child(pid) is None and 'QA_SPAWN' not in trace();node('Importowany GGUF');old()
start_button();mark('QA_HEALTH_OK');wait_child(pid,True);stop_idle(pid)
# Real SAF copy halt immediately after durable authenticated 8 MiB checkpoint, no resident candidate.
private('touch','files/qa-import-hold-checkpoint073');choose('qa-large072.gguf');mark('QA_COMMITTED_CHECKPOINT')
assert child(pid) is None;adb('shell','am','force-stop',PKG);pid=start()
assert snapshot()==after and child(pid) is None;old()
orphans=[n for n in candidates() if n.startswith('.import-')];assert len(orphans)==1 and name in candidates()
part=adb('exec-out','run-as',PKG,'cat','files/'+orphans[0]);assert part==FILES['qa-large072.gguf'][:8*1024*1024]
j=digest_journal();private('rm','-f','files/qa-import-hold-checkpoint073')
review();node('Niedokończony import GGUF');confirm('Zachowaj')
assert digest_journal()==j and snapshot()==after and orphans[0] in candidates()
capture('import073-copy-review-cancelled')
review();node('Niedokończony import GGUF');confirm('Usuń tylko ten import')
node('Potwierdzony niedokończony import zamknięty.');assert journal() is None and candidates()==[name] and snapshot()==after and child(pid) is None
old();assert adb('exec-out','run-as',PKG,'cat','files/'+name)==FILES['qa-good072.gguf'];original_files()
save('import073-copy-recovery.json',{'prior':after,'after':snapshot(),'journal_sha':j,'partial_bytes':len(part),'partial_sha':hashlib.sha256(part).hexdigest(),'only_registered_remains':candidates()==[name],'journal_removed':journal() is None})
capture('import073-copy-recovered');(OUT/'import073-copy-trace.log').write_text(trace(),encoding='utf-8')
# Crucial actual previous selected engine explicit start AFTER orphan reconciliation.
chat();start_button();mark('QA_HEALTH_OK',2);post_orphan_child=wait_child(pid,True);stop_idle(pid);save('import073-previous-usable.json',{'child':post_orphan_child,'prior':after,'after':snapshot(),'idle_reaped':child(pid) is None})
# Staged force-stop with exact prior selected custom remains, no candidate engine.
private('touch','files/qa-import-hold-stage072');chat();choose('qa-good072.gguf');mark('QA_STAGED')
assert child(pid) is None;adb('shell','am','force-stop',PKG);pid=start()
assert snapshot()==after and child(pid) is None;old()
staged=[n for n in candidates() if n!=name];assert len(staged)==1 and staged[0].startswith('imported-')
saved=adb('exec-out','run-as',PKG,'cat','files/'+staged[0]);assert saved==FILES['qa-good072.gguf'];j2=digest_journal()
private('rm','-f','files/qa-import-hold-stage072');review();node('Niedokończony import GGUF');confirm('Usuń tylko ten import');node('Potwierdzony niedokończony import zamknięty.')
assert journal() is None and snapshot()==after and candidates()==[name];old();original_files()
(OUT/'import073-staged-trace.log').write_text(trace(),encoding='utf-8');save('import073-staged-recovery.json',{'prior':after,'after':snapshot(),'journal_sha':j2,'staged_sha':hashlib.sha256(saved).hexdigest(),'staged_bytes':len(saved),'only_registered_remains':True,'journal_removed':True})
# New actual import after explicit recovery; normal selected registry commit retains previous registered custom bytes.
chat();choose('qa-good072.gguf');mark('QA_IMPORT_FINISHED selected=true',1);node('Importowany model gotowy.');wait_child(pid,True)
later=snapshot();assert len(later['registry'])==2 and name in candidates() and later['selected']!=name and journal() is None
assert adb('exec-out','run-as',PKG,'cat','files/'+name)==FILES['qa-good072.gguf'];old();stop_idle(pid)
save('import073-new-after-recovery.json',{'prior':after,'after':later,'previous_custom_preserved':True,'journal_removed':True})
# Legacy unproven orphan remains; explicit review cannot offer deletion and next import remains held.
legacy='.import-'+'a'*32+'.part';private('touch','files/'+legacy);review();node('Nie ma potwierdzonego dziennika importu.');assert legacy in candidates() and journal() is None and snapshot()==later
chat();choose('qa-good072.gguf');node('Zachowano niedokończony import.');assert legacy in candidates() and snapshot()==later and journal() is None and child(pid) is None
capture('import073-legacy-held');(OUT/'import073-complete-trace.log').write_text(trace(),encoding='utf-8');save('import073-legacy-held.json',{'legacy':legacy,'unchanged':True,'journal_absent':True})
# Independent disposable reset only after recording earlier proof. Preactivation-mark crash remains HOLD.
adb('shell','am','force-stop',PKG);adb('shell','pm','clear',PKG);fresh_no_write=True;pid=init();initial=snapshot(allow_absent=True);old();assert candidates()==[]
fresh_no_write=False
private('touch','files/qa-import-hold-activation073');choose('qa-good072.gguf');mark('QA_ACTIVATION_POSSIBLE')
assert child(pid) is None;adb('shell','am','force-stop',PKG);pid=start();assert snapshot()==initial and child(pid) is None
uncertain=candidates();assert len(uncertain)==1 and uncertain[0].startswith('imported-')
j3=digest_journal();review();node('Brak potwierdzonego zarejestrowanego modelu');assert digest_journal()==j3 and candidates()==uncertain and snapshot()==initial and child(pid) is None
old();original_files();capture('import073-activation-held');save('import073-activation-held.json',{'candidate':uncertain[0],'journal_sha':j3,'old_pointer_preserved':True,'no_child':True})
assert 'QA_UNEXPECTED_TRANSPORT' not in trace()
print('PASS actual Android authenticated journal recovery copy/staged exact discard, legacy and activation uncertainty HOLD, previous selection usable and new import after recovery, no inference')
