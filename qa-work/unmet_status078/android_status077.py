"""Actual API35 visible local-only no-output goal status, disposable synthetic history only."""
import os,time,re,json,hashlib,unicodedata,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,last_turn,OUT,_dump_once
from diag078 import Trace,UI,owner_class,exact_nodes,bounds,visible
diag=Trace(OUT/"native-runtime"/"diagnostic078.txt")
diag.record("START","BEGIN",case="INIT")
import android_input065
from android_input065 import send_exact
from pending_contract_fixture065 import FILES,PREP
P='pl.localagent.ai.bob';ACT=P+'/pl.localagent.ai.MainActivity';ROOT='/sdcard/Documents/BobQA';PICKERS={'com.google.android.documentsui','com.android.documentsui'}
diag.check('A008_0',lambda: os.getenv('BOB_DISPOSABLE_HISTORY')=='1');diag.check('A008_1',lambda: os.getenv('ANDROID_SERIAL')=='emulator-5554');diag.check('A008_2',lambda: adb('get-serialno').strip()==b'emulator-5554')
diag.check('A009_0',lambda: adb('shell','getprop','ro.build.version.sdk').strip()==b'35');diag.check('A009_1',lambda: adb('shell','getprop','ro.product.cpu.abi').strip()==b'x86_64')
sha=lambda b:hashlib.sha256(b).hexdigest()
ascii_text=lambda t:''.join(c for c in unicodedata.normalize('NFKD',t.replace('ł','l').replace('Ł','L')) if not unicodedata.combining(c))
CASES=json.loads(Path(__file__).with_name('locked.json').read_text())
NOTICE='Nie powstał model 3D.'
IDLE='Nie mam bieżącego zadania wykonywanego w tle w tej aplikacji.'
KEY='unmet_goal073'
LOCAL='Ta wiadomość: lokalnie (bez publicznych i zdalnych odczytów)'
STD='Ta wiadomość: standardowo'
def owner():
 # Exact component extraction proven in stage1 native web fixture.
 raw=adb('shell','dumpsys','activity','activities').decode('utf-8','strict')
 lines=[line for line in raw.splitlines() if 'mResumedActivity:' in line or 'topResumedActivity=' in line]
 components={v for line in lines for v in re.findall(r'(?<![A-Za-z0-9_.])([A-Za-z0-9_.]+/[A-Za-z0-9_.]+)(?![A-Za-z0-9_.])',line)}
 if len(components)!=1:return None
 component=next(iter(components));pkg=component.split('/',1)[0]
 if pkg==P and component!=ACT:return None
 return pkg
ui=UI(adb,owner,diag,_dump_once)
dump=ui.dump
# Original input algorithm retained; stronger unique/fresh app-only checks, no screen capture.
android_input065.wait_for=ui.input_wait
android_input065.node=ui.node
android_input065.tap=ui.tap
android_input065.capture=ui.capture
android_input065.adb=ui.input_adb
def exact(r,label,packages={P}):
 xs=exact_nodes(r,label,packages);diag.observe(owner_class(owner()),len(xs),len(xs)==1 and xs[0].get('enabled')=='true')
 return xs[0] if len(xs)==1 else None
def press(label,packages={P}):
 diag.check('TAP',lambda:label in {'Narzędzia i ustawienia','Wyczyść historię rozmowy','Wyczyść','Czat','Projekt: wybierz folder','USE THIS FOLDER','ALLOW',STD})
 n=ui.wait('W032',lambda r:exact(r,label,packages) if owner() in packages else None,timeout=35)
 r=ET.fromstring(dump());m=exact(r,label,packages);diag.check('A033_0',lambda: owner() in packages);diag.check('A033_1',lambda: m is not None);diag.check('A033_2',lambda: bounds(m)==bounds(n));diag.check('A033_3',lambda: m.get('enabled')=='true')
 diag.check('TAP',lambda:owner() in packages and owner()==m.get('package'));x,y,X,Y=bounds(m);adb('shell','input','tap',str((x+X)//2),str((y+Y)//2));time.sleep(.35)
def reveal(label):
 for i in range(20):
  r=ET.fromstring(dump());diag.check('VISIBLE',lambda:owner()==P)
  if any(n.get('package')==P and visible(n) and label in n.get('text','') for n in r.iter('node')):return
  scroll=[n for n in r.iter('node') if n.get('package')==P and n.get('class')=='android.widget.ScrollView' and visible(n)]
  if len(scroll)!=1:time.sleep(.4);continue
  a,b,c,d=bounds(scroll[0])
  if d-b<=100:time.sleep(.4);continue
  diag.check('VISIBLE',lambda:owner()==P)
  adb('shell','input','swipe',str((a+c)//2),str(b+30 if i<10 else d-30),str((a+c)//2),str(d-30 if i<10 else b+30),'450');time.sleep(.5)
 diag.record('VISIBLE','HOLD',code='MISSING');raise AssertionError('missing current response marker')
def wait_text(label):
 reveal(label)
 return ui.wait('W036',lambda r:any(n.get('package')==P and visible(n) and label in n.get('text','') for n in r.iter('node')) if owner()==P else None,timeout=35)
def prefs():
 diag.record('PREFS','BEGIN')
 for _ in range(10):
  try:
   parsed=ET.fromstring(adb('exec-out','run-as',P,'cat','shared_prefs/private_agent.xml'));diag.record('PREFS','PASS');return parsed
  except ET.ParseError:time.sleep(.35)
 diag.record('PREFS','HOLD',code='ParseError');raise AssertionError('prefs unavailable')
def test_remote(*args):
 r=subprocess.run(['adb','shell',*args],capture_output=True,timeout=40)
 diag.check('PREFS',lambda:r.returncode in (0,1) and not r.stdout and not r.stderr)
 return r.returncode==0
def history(initial=False):
 if initial:
  diag.check('PREFS',lambda:test_remote('run-as',P,'test','-d','.'))
  missing=[not test_remote('run-as',P,'test','-e',name) for name in ('shared_prefs/private_agent.xml','shared_prefs/private_agent.xml.bak')]
  if all(missing):return []
 e=prefs().find("string[@name='chat_history']");return json.loads(e.text) if e is not None and e.text else []
def media():
 # Literal remote test avoids nested shell grouping; absent and empty both no media.
 if not test_remote('run-as',P,'test','-d','files/chat-previews'):return []
 return adb('shell','run-as',P,'ls','-1','files/chat-previews').decode().splitlines()
def start():
 diag.record('START','BEGIN');adb('shell','am','start','-W','-n',ACT);ui.wait('W046',lambda r:any(n.get('package')==P and visible(n) and 'Bob AI' in (n.get('text','')+' '+n.get('content-desc','')) for n in r.iter('node')) if owner()==P else None,timeout=60);ui.wait('W047',lambda r:exact(r,STD) if owner()==P else None,timeout=60)
def clean(initial=False):
 diag.check('A049_0',lambda: not media())
 diag.check('A050_0',lambda: all(not x.get('image') and not x.get('archive') and not x.get('url') for x in history(initial=initial)))
 diag.check('A051_0',lambda: adb('shell','settings','get','global','airplane_mode_on').strip()==b'1')
def send(text,expected,visible_expected=None):
 q=ascii_text(text);diag.check('A053_0',lambda: q.isascii());diag.check('A053_1',lambda: owner()==P)
 ui.wait('W054',lambda r:exact(r,STD),timeout=35);press(STD);ui.wait('W054_1',lambda r:exact(r,LOCAL),timeout=35)
 diag.record('INPUT','BEGIN');send_exact(q);diag.record('INPUT','PASS')
 diag.record('PAIR','BEGIN');last_turn(expected,submitted=q);diag.record('PAIR','PASS')
 wait_text(visible_expected or expected)
 ui.wait('W058',lambda r:exact(r,STD),timeout=35);diag.check('A058_0',lambda: history()[-2]['content']==q)
 clean();return history()[-1]
def anchor(row):return row.get('anchor',{}).get(KEY)
def assertroot(row,goal,turn,state,depth,project=None):
 a=anchor(row);diag.check('A062_0',lambda: a);diag.check('A062_1',lambda: a['goal_sha']==sha(ascii_text(goal).encode()));diag.check('A062_2',lambda: a['turn_sha']==sha(ascii_text(turn).encode()));diag.check('A062_3',lambda: a['status']==state);diag.check('A062_4',lambda: a['depth']==depth)
 if project is not None:diag.check('A063_0',lambda: a['project']==project)
 return a['project']
def clear():
 press('Narzędzia i ustawienia');reveal('Wyczyść historię rozmowy');press('Wyczyść historię rozmowy');ui.wait('W065',lambda r:any(n.get('package')==P and visible(n) and 'Wyczyścić rozmowę?' in n.get('text','') for n in r.iter('node')) if owner()==P else None,timeout=35);press('Wyczyść');ui.wait('W066',lambda r:True if not history() else None,timeout=35)
 if not exact(ET.fromstring(dump()),STD):press('Czat')
 ui.wait('W068',lambda r:exact(r,STD),timeout=35);diag.check('A068_0',lambda: not history())
def select_project():
 # Test-only initial URI lands in exact synthetic folder; real provider grant.
 diag.check('A071_0',lambda: adb('shell','readlink','-f','/sdcard/Documents').strip()==b'/storage/emulated/0/Documents')
 diag.check('A072_0',lambda: not test_remote('test','-e','/sdcard/Documents/BobQA'))
 adb('shell','mkdir',ROOT)
 diag.check('A074_0',lambda: adb('shell','readlink','-f',ROOT).strip()==b'/storage/emulated/0/Documents/BobQA')
 for name,raw in FILES.items():
  f=OUT/name;f.write_bytes(raw);adb('push',str(f),ROOT+'/'+name);diag.check('A076_0',lambda: adb('exec-out','cat',ROOT+'/'+name)==raw)
 press('Projekt: wybierz folder')
 r=ET.fromstring(dump());ui.wait('W078',lambda x:True if owner() in PICKERS and any(n.get('package') in PICKERS and n.get('text')=='BobQA' for n in x.iter('node')) else None,timeout=35)
 press('USE THIS FOLDER',PICKERS);press('ALLOW',PICKERS);wait_text('Projekt: BobQA')
 diag.check('A080_0',lambda: prefs().find("string[@name='tree']") is not None)
 ui.wait('W081',lambda r:exact(r,STD),timeout=35)
def verify_project():
 diag.check('A083_0',lambda: sorted(adb('shell','find',ROOT,'-type','f').decode().splitlines())==sorted(ROOT+'/'+k for k in FILES))
 diag.check('A084_0',lambda: all(adb('exec-out','cat',ROOT+'/'+k)==raw for k,raw in FILES.items()))
def main():
 # Disable guest network before first app launch. No app special permission,
 # model service, semantic provider injection or public task.
 adb('shell','cmd','connectivity','airplane-mode','enable');adb('shell','svc','wifi','disable');adb('shell','svc','data','disable')
 diag.check('A089_0',lambda: adb('shell','settings','get','global','airplane_mode_on').strip()==b'1')
 start();diag.check('A090_0',lambda: not history(initial=True));diag.check('A090_1',lambda: not media());clean(initial=True)
 public_before=set(adb('shell','find','/sdcard/Download','/sdcard/Documents','-type','f').decode().splitlines())
 proof=[]
 for c in CASES[:4]:
  diag.record('CASE','BEGIN',case=c['id'])
  if history(initial=True):clear()
  g,q,t=c['goal'],c['turn'],c['follow']
  r=send(g,NOTICE);project=assertroot(r,g,g,'needs_design',0)
  r=send(q,IDLE);diag.check('A097_0',lambda: ascii_text(g) in r['content']);diag.check('A097_1',lambda: NOTICE in r['content']);assertroot(r,g,q,'idle_status077',1,project)
  if c['id']=='P02':
   before=history();adb('shell','am','force-stop',P);start();diag.check('A099_0',lambda: history()==before);diag.check('A099_1',lambda: anchor(history()[-1])==anchor(r));wait_text(IDLE);clean()
   print('PASS actual force-stop/restart exact retained status pair, no replay',flush=True)
  r=send(t,'Nadal chodzi o polecenie:');diag.check('A101_0',lambda: ascii_text(g) in r['content']);diag.check('A101_1',lambda: NOTICE in r['content']);assertroot(r,g,t,'needs_design',2,project)
  diag.check('A102_0',lambda: len(history())==6);proof.append({'id':c['id'],'goal_sha':anchor(r)['goal_sha'],'status_visible':True,'exact_no_output':True,'followup_root':True});print('PASS native status '+c['id'],flush=True)
 clear()
 c=CASES[4];diag.record('CASE','BEGIN',case=c['id']);send(c['goal'],NOTICE);send(c['turn'],'Zaczynamy od nowa');r=send(c['follow'],'Nie mam',visible_expected='Nie mam');diag.check('A104_0',lambda: anchor(r) is None);diag.check('A104_1',lambda: ascii_text(c['goal']) not in r['content']);print('PASS actual context reset holds old root',flush=True)
 clear()
 c=CASES[5];diag.record('CASE','BEGIN',case=c['id']);send(c['goal'],NOTICE);send(c['turn'],'= 77');r=send(c['follow'],'Ostatnie obliczenie');diag.check('A106_0',lambda: anchor(r) is None);print('PASS independent calculator status supersedes old root',flush=True)
 clear()
 c=CASES[6];diag.record('CASE','BEGIN',case=c['id']);r=send(c['goal'],NOTICE);diag.check('A108_0',lambda: anchor(r)['project']=='none');before=history();select_project();diag.check('A108_1',lambda: history()==before);verify_project()
 r=send(c['turn'],IDLE);diag.check('A109_0',lambda: anchor(r) is None);diag.check('A109_1',lambda: ascii_text(c['goal']) not in r['content']);print('PASS actual SAF project owner change holds previous root',flush=True)
 clear()
 c=CASES[7];diag.record('CASE','BEGIN',case=c['id']);r=send(PREP,'Przygotowałem ograniczoną poprawkę');draft=prefs().find("string[@name='local_patch_draft']");diag.check('A111_0',lambda: draft is not None);diag.check('A111_1',lambda: draft.text)
 send(c['goal'],NOTICE)
 r=send(c['turn'],'Poprawka: Price.py');diag.check('A113_0',lambda: not anchor(r));diag.check('A113_1',lambda: 'Samo sprawdzenie stanu niczego nie zapisuje ani nie uruchamia.' in r['content'])
 current=prefs().find("string[@name='local_patch_draft']");diag.check('A114_0',lambda: current is not None);diag.check('A114_1',lambda: current.text==draft.text)
 verify_project();clean();diag.check('A115_0',lambda: set(adb('shell','find','/sdcard/Download','/sdcard/Documents','-type','f').decode().splitlines())==public_before|{ROOT+'/'+k for k in FILES});print('PASS actual unrelated pending patch conserved, no project write',flush=True)
 (OUT/'status-proof.json').write_text(json.dumps({'actual_visible_positive':proof,'controls':['reset','new_calculator','foreign_saf_owner','pending_patch'],'restart_exact':True,'media_count':len(media()),'project_files_unchanged':True,'local_only_each_turn':True,'guest_airplane_mode':True,'running_ui_not_exercised':True},ensure_ascii=False,sort_keys=True))
 diag.record('FINISH','PASS')
 print('PASS actual native status continuity 4/4 plus reset/new goal/foreign owner/pending peer/restart; no source or media writes',flush=True)
if __name__=='__main__':
 try:main()
 except Exception as e:
  code=type(e).__name__ if type(e).__name__ in ('AssertionError','RuntimeError','TimeoutExpired','CalledProcessError','ValueError','KeyError','ParseError') else 'OTHER'
  if not diag.events or diag.events[-1]['event']!='HOLD':diag.record(diag.events[-1]['phase'] if diag.events else 'START','HOLD',code=code if code in __import__('diag078').CODES else 'OTHER')
  print('HOLD native status '+code,flush=True)
  raise SystemExit(1) from None
