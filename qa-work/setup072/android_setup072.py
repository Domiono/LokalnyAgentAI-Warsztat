"""Actual disposable Android UI + normal sleep children. No weights or inference."""
import os,time,re,json,atexit,xml.etree.ElementTree as ET
from android_controls import adb,node,tap,wait_for,capture,OUT
from android_perf_evidence066 import start,check_alive
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity'
def private(*a):return adb('shell','run-as',PKG,*a)
def trace():return adb('logcat','-d','-s','BobSetup072:I').decode('utf-8','replace')
def mark(q,count=1,timeout=25):
 t=time.monotonic()+timeout
 while time.monotonic()<t:
  x=trace()
  if x.count(q)>=count:return x
  time.sleep(.2)
 raise AssertionError('missing setup marker '+q)
def snapshot():
 # Fresh setup may have no prefs file at all; list first, parse only actual present file.
 files=private('ls','-a','shared_prefs').decode('utf-8','replace').splitlines() if b'shared_prefs' in private('ls','-a') else []
 if 'private_agent.xml' not in files:return {'selected':None,'legacy':None,'history':[]}
 root=ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/private_agent.xml'))
 assert root.tag=='map'
 sel=root.find("string[@name='selected_model']");old=root.find("boolean[@name='use7b']");h=root.find("string[@name='chat_history']")
 return {'selected':None if sel is None else sel.text,'legacy':None if old is None else old.get('value'),'history':[] if h is None else json.loads(h.text)}
def child(pid):
 rows=adb('shell','ps','-A','-o','PID,PPID,NAME').decode().splitlines();p=pid.decode()
 kids=[r.split()[0] for r in rows if len(r.split())>=3 and r.split()[1]==p]
 assert len(kids)<=1,kids
 return kids[0] if kids else None
def wait_child(pid,want,timeout=15):
 t=time.monotonic()+timeout
 while time.monotonic()<t:
  check_alive(pid,'setup-child')
  c=child(pid)
  if (c is not None)==want:return c
  time.sleep(.15)
 raise AssertionError('owned child state')
def start_button():
 tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.Button' and n.get('text')=='Włącz rozmowę' and n.get('enabled')=='true'),None)))
def stop_button():tap(node('Przerwij ładowanie modelu'))
@atexit.register
def preserve():
 try:(OUT/'setup072-trace.log').write_text(trace(),encoding='utf-8')
 except Exception:pass
 try:(OUT/'setup072-state.json').write_text(json.dumps(snapshot(),ensure_ascii=False),encoding='utf-8')
 except Exception:pass
private('mkdir','-p','files');private('touch','files/qa-setup072');private('rm','-f','files/qa-setup-ready072')
adb('logcat','-c')
pid=start();before=snapshot();assert before['history']==[]
# Manual direct preloading can now stop on real UI before readiness, no history.
start_button();mark('QA_SPAWN alive=true',1);p1=wait_child(pid,True);t=time.monotonic();stop_button()
mark('QA_STOPPED engine=null',1);wait_child(pid,False);assert time.monotonic()-t<15 and snapshot()==before
node('Ładowanie modelu przerwane.');capture('setup072-explicit-stop')
# Same selected model can be explicitly started later, with actual ready child.
private('touch','files/qa-setup-ready072');start_button();mark('QA_READY',1)
p2=wait_child(pid,True);node('Model działa lokalnie.');assert snapshot()==before
# Genuine installed other profile activation first releases old owner, then stop new preload.
private('rm','-f','files/qa-setup-ready072')
tap(node('Model:'));tap(node('Bielik 1,5B · rozmowa'))
mark('QA_SPAWN alive=true model=bielik-15b-chat.gguf',1);p3=wait_child(pid,True);assert p3!=p2
stop_button();mark('QA_STOPPED engine=null',2);wait_child(pid,False);assert snapshot()==before
node('Ładowanie modelu przerwane.');capture('setup072-profile-rollback')
# New explicit setup, actual Android HOME and actual ComponentCallbacks2 command.
start_button();mark('QA_SPAWN alive=true',4);p4=wait_child(pid,True)
adb('shell','input','keyevent','KEYCODE_HOME');mark('QA_HOME')
# No global memory allocation, no synthetic measured pressure. Request OS trim callback only.
trim=adb('shell','am','send-trim-memory',PKG,'COMPLETE');(OUT/'setup072-trim-command.txt').write_bytes(trim)
rows=mark('QA_TRIM level=80 hidden=true',timeout=15)
mark('QA_STOPPED engine=null',3);wait_child(pid,False)
adb('shell','am','start','-W','-f','0x20000000','-n',ACT);check_alive(pid,'setup-return');rows=mark('QA_START',2)
keys=['QA_HOME','QA_TRIM level=80 hidden=true','QA_STOPPED engine=null','QA_START'];pos=[];owners=[]
for key in keys:
 start_at=pos[-1]+1 if pos else 0;i=rows.index(key,start_at);pos.append(i)
 owners.append(re.search(r'owner=([a-f0-9]{32})',rows[i:].splitlines()[0]).group(1))
assert len(set(owners))==1 and pos==sorted(pos)
(OUT/'setup072-background-owner.json').write_text(json.dumps({'pid_before':pid.decode(),'pid_after':pid.decode(),'owner':owners[0],'marker_order':pos,'trim_level':80}),encoding='utf-8')
node('Ładowanie modelu przerwane.');assert snapshot()==before
time.sleep(2);assert child(pid) is None and trace().count('QA_SPAWN alive=true')==4 and 'QA_UNEXPECTED_TRANSPORT' not in trace()
capture('setup072-background-stop')
# Fresh explicit start only, no automatic retry/replay.
private('touch','files/qa-setup-ready072');start_button();mark('QA_SPAWN alive=true',5);mark('QA_READY',2)
p5=wait_child(pid,True);node('Model działa lokalnie.');assert snapshot()==before and 'QA_UNEXPECTED_TRANSPORT' not in trace()
(OUT/'setup072-process-proof.json').write_text(json.dumps({'activity_pid':pid.decode(),'explicit_cancel_child':p1,'first_ready_child':p2,'selection_cancel_child':p3,'background_cancel_child':p4,'fresh_ready_child':p5,'selected_and_history_unchanged':True,'spawns':5,'stopped':3,'inference_requests':0}),encoding='utf-8')
capture('setup072-fresh-ready')
# Existing idle grace regression; no forced raw PID kill or owner-death claim.
adb('shell','input','keyevent','KEYCODE_HOME');mark('QA_HOME',2);wait_child(pid,False,timeout=45);mark('QA_IDLE_RELEASE engine=null',timeout=10)
adb('shell','am','start','-W','-f','0x20000000','-n',ACT);check_alive(pid,'idle-return')
assert child(pid) is None and trace().count('QA_SPAWN alive=true')==5 and snapshot()==before
capture('setup072-idle-release')
(OUT/'setup072-idle-proof.json').write_text(json.dumps({'pid':pid.decode(),'child_absent':True,'spawns':5,'idle_released':True,'snapshot':snapshot(),'initial_snapshot':before}),encoding='utf-8')
print('PASS actual Android setup UI explicit cancel/profile rollback/hidden critical callback, exact owned children gone, only fresh setup after return, no weights or inference')
