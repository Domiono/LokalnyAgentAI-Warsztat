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
 if b'shared_prefs' not in private('ls','-a') or b'private_agent.xml' not in private('ls','-a','shared_prefs'):return {'selected':None,'legacy':None,'registry':[],'history':[]}
 r=ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'))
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
def save(name,data):(OUT/name).write_text(json.dumps(data,ensure_ascii=False,sort_keys=True),encoding='utf-8')
def init():
 private('mkdir','-p','files');private('touch','files/qa-import072');adb('logcat','-c');return start()
def stop_idle(pid):
 adb('shell','input','keyevent','KEYCODE_HOME');wait_child(pid,False,timeout=45);mark('QA_IDLE_RELEASE engine=null')
 adb('shell','am','start','-W','-f','0x20000000','-n',ACT);check_alive(pid,'idle-return')
def restart():
 adb('shell','am','force-stop',PKG);return start()
@atexit.register
def preserve():
 try:(OUT/'import072-last-trace.log').write_text(trace(),encoding='utf-8')
 except Exception:pass
 try:save('import072-last-state.json',snapshot())
 except Exception:pass
install_files();pid=init();before=snapshot();old();assert before['history']==[] and candidates()==[]
# Real healthy old synthetic process stays resident during invalid/cancelled copy.
private('touch','files/qa-import-ready072');start_button();mark('QA_HEALTH_OK');oldchild=wait_child(pid,True);node('Model działa lokalnie.')
choose('qa-bad072.gguf');mark('QA_IMPORT_FINISHED selected=false',1);old();assert snapshot()==before and candidates()==[] and child(pid)==oldchild
capture('import072-invalid-held');invalid_child=child(pid)
private('touch','files/qa-import-hold-copy072');choose('qa-large072.gguf');mark('QA_COPY_FIRST')
tap(node('Przerwij import/ładowanie modelu'));mark('QA_IMPORT_FINISHED selected=false',2)
node('Import lub ładowanie przerwane.');old();assert snapshot()==before and candidates()==[] and child(pid)==oldchild
private('rm','-f','files/qa-import-hold-copy072');capture('import072-copy-cancelled');cancel_child=child(pid)
# Complete staged candidate but actual normal child never reports synthetic-ready.
private('rm','-f','files/qa-import-ready072');private('touch','files/qa-import-fail-health072')
choose('qa-good072.gguf');mark('QA_SPAWN alive=true imported=true');mark('QA_IMPORT_FINISHED selected=false',3);wait_child(pid,False)
old();assert snapshot()==before and candidates()==[];private('rm','-f','files/qa-import-fail-health072');capture('import072-health-held');save('import072-child-proof.json',{'old_child':oldchild,'after_invalid':invalid_child,'after_copy_cancel':cancel_child,'after_health_failure':child(pid),'old_bytes_retained':True})
# Ready child is decisive; atomic selected+registry pointer must name exact new bytes.
private('touch','files/qa-import-ready072');choose('qa-good072.gguf');mark('QA_IMPORT_FINISHED selected=true',1)
node('Importowany model gotowy.');wait_child(pid,True);after=snapshot();name=after['selected']
assert re.fullmatch(r'imported-[a-f0-9]{32}\.gguf',name) and after['registry']==[name+':128:'+hashlib.sha256(FILES['qa-good072.gguf']).hexdigest()] and after['history']==[]
assert adb('exec-out','run-as',PKG,'cat','files/'+name)==FILES['qa-good072.gguf'];old();assert candidates()==[name]
save('import072-before.json',before);save('import072-selected.json',after);capture('import072-selected')
stop_idle(pid);trace1=trace();assert 'QA_UNEXPECTED_TRANSPORT' not in trace1
(OUT/'import072-first-trace.log').write_text(trace1,encoding='utf-8')
# Real restart with exact registered pointer; no automatic health/spawn. Explicit ready still possible.
adb('logcat','-c');pid=restart();assert snapshot()==after and child(pid) is None and 'QA_SPAWN' not in trace();node('Importowany GGUF');old()
start_button();mark('QA_HEALTH_OK');wait_child(pid,True);stop_idle(pid)
# Crash during real SAF copy with no resident engine. Old selected custom and bytes survive; orphan partial holds retry.
private('touch','files/qa-import-hold-copy072');choose('qa-large072.gguf');mark('QA_COPY_FIRST')
assert child(pid) is None;adb('shell','am','force-stop',PKG)
pid=start();assert snapshot()==after and child(pid) is None;old()
orphans=[n for n in candidates() if n.startswith('.import-')];assert len(orphans)==1 and name in candidates()
part=adb('exec-out','run-as',PKG,'cat','files/'+orphans[0]);assert 0<len(part)<len(FILES['qa-large072.gguf']) and part==FILES['qa-large072.gguf'][:len(part)]
private('rm','-f','files/qa-import-hold-copy072');choose('qa-good072.gguf');node('Zachowano niedokończony import.')
assert snapshot()==after and candidates()==sorted([name,orphans[0]]) and child(pid) is None
original_files();save('import072-crash-copy.json',{'selected':snapshot(),'candidate_names':candidates(),'old_sha':hashlib.sha256(OLD).hexdigest(),'partial_sha':hashlib.sha256(part).hexdigest(),'partial_bytes':len(part),'no_child':True});capture('import072-crash-copy-held')
trace2=trace();assert 'QA_UNEXPECTED_TRANSPORT' not in trace2;(OUT/'import072-copy-crash-trace.log').write_text(trace2,encoding='utf-8')
# Independent disposable reset only after recording proof; no product orphan cleanup claim.
adb('shell','am','force-stop',PKG);adb('shell','pm','clear',PKG);pid=init();initial=snapshot();old();assert candidates()==[]
private('touch','files/qa-import-hold-stage072');choose('qa-good072.gguf');mark('QA_STAGED')
assert child(pid) is None;adb('shell','am','force-stop',PKG);pid=start()
assert snapshot()==initial and child(pid) is None;old();final=candidates();assert len(final)==1 and final[0].startswith('imported-')
staged=adb('exec-out','run-as',PKG,'cat','files/'+final[0]);assert staged==FILES['qa-good072.gguf']
private('rm','-f','files/qa-import-hold-stage072');choose('qa-good072.gguf');node('Zachowano niedokończony import.')
assert snapshot()==initial and candidates()==final and child(pid) is None;old();original_files()
save('import072-crash-stage.json',{'selected':snapshot(),'candidate_names':final,'old_sha':hashlib.sha256(OLD).hexdigest(),'staged_sha':hashlib.sha256(staged).hexdigest(),'staged_bytes':len(staged),'no_child':True});capture('import072-crash-stage-held')
assert 'QA_UNEXPECTED_TRANSPORT' not in trace()
print('PASS actual Android SAF old healthy owner preserved on invalid/copy cancellation, health failure rolled back, exact registered selection after restart, copy/staged crash old pointer/bytes retained and orphan blocks retry, no inference')
