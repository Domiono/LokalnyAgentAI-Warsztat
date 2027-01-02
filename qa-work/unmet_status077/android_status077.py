"""Actual API35 visible local-only no-output goal status, disposable synthetic history only."""
import os,time,re,json,hashlib,unicodedata,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,dump,wait_for,last_turn,OUT
from android_input065 import send_exact
from pending_contract_fixture065 import FILES,PREP
P='pl.localagent.ai.bob';ACT=P+'/pl.localagent.ai.MainActivity';ROOT='/sdcard/Documents/BobQA';PICKERS={'com.google.android.documentsui','com.android.documentsui'}
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.getenv('ANDROID_SERIAL')=='emulator-5554' and adb('get-serialno').strip()==b'emulator-5554'
assert adb('shell','getprop','ro.build.version.sdk').strip()==b'35' and adb('shell','getprop','ro.product.cpu.abi').strip()==b'x86_64'
sha=lambda b:hashlib.sha256(b).hexdigest()
ascii_text=lambda t:''.join(c for c in unicodedata.normalize('NFKD',t.replace('ł','l').replace('Ł','L')) if not unicodedata.combining(c))
CASES=json.loads(Path(__file__).with_name('locked.json').read_text())
NOTICE='Nie powstał model 3D.'
IDLE='Nie mam bieżącego zadania wykonywanego w tle w tej aplikacji.'
KEY='unmet_goal073'
LOCAL='Ta wiadomość: lokalnie (bez publicznych i zdalnych odczytów)'
STD='Ta wiadomość: standardowo'
def owner():
 hits=set()
 for line in adb('shell','dumpsys','activity','activities').decode('utf-8','replace').splitlines():
  if 'mResumedActivity:' in line or 'topResumedActivity=' in line:
   m=re.search(r'\bu\d+\s+([A-Za-z0-9._]+)/[^\s}]+',line)
   if m:hits.add(m.group(1))
 return next(iter(hits)) if len(hits)==1 else None
def bounds(n):return tuple(map(int,re.findall(r'\d+',n.get('bounds',''))))
def visible(n):
 b=bounds(n);return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def exact(r,label,packages={P}):
 xs=[n for n in r.iter('node') if n.get('package') in packages and visible(n) and (n.get('text')==label or n.get('content-desc')==label or (n.get('class')=='android.widget.Button' and n.get('text','').casefold()==label.casefold()))]
 return xs[0] if len(xs)==1 else None
def press(label,packages={P}):
 n=wait_for(lambda r:exact(r,label,packages) if owner() in packages else None,timeout=35)
 r=ET.fromstring(dump());m=exact(r,label,packages);assert owner() in packages and m is not None and bounds(m)==bounds(n) and m.get('enabled')=='true'
 x,y,X,Y=bounds(m);adb('shell','input','tap',str((x+X)//2),str((y+Y)//2));time.sleep(.35)
def wait_text(label):
 return wait_for(lambda r:any(n.get('package')==P and visible(n) and label in n.get('text','') for n in r.iter('node')) if owner()==P else None,timeout=35)
def prefs():
 for _ in range(10):
  try:return ET.fromstring(adb('exec-out','run-as',P,'cat','shared_prefs/private_agent.xml'))
  except ET.ParseError:time.sleep(.35)
 raise AssertionError('prefs unavailable')
def history():
 e=prefs().find("string[@name='chat_history']");return json.loads(e.text) if e is not None and e.text else []
def media():
 return adb('shell','run-as',P,'sh','-c','if [ -d files/chat-previews ]; then ls -1 files/chat-previews; fi').decode().splitlines()
def start():
 adb('shell','am','start','-W','-n',ACT);wait_for(lambda r:exact(r,STD) if owner()==P else None,timeout=60)
def clean():
 assert not media()
 assert all(not x.get('image') and not x.get('archive') and not x.get('url') for x in history())
 assert adb('shell','settings','get','global','airplane_mode_on').strip()==b'1'
def send(text,expected,visible_expected=None):
 q=ascii_text(text);assert q.isascii() and owner()==P
 wait_for(lambda r:exact(r,STD),timeout=35);press(STD);wait_for(lambda r:exact(r,LOCAL),timeout=35)
 send_exact(q)
 last_turn(expected,submitted=q)
 wait_text(visible_expected or expected)
 wait_for(lambda r:exact(r,STD),timeout=35);assert history()[-2]['content']==q
 clean();return history()[-1]
def anchor(row):return row.get('anchor',{}).get(KEY)
def assertroot(row,goal,turn,state,depth,project=None):
 a=anchor(row);assert a and a['goal_sha']==sha(ascii_text(goal).encode()) and a['turn_sha']==sha(ascii_text(turn).encode()) and a['status']==state and a['depth']==depth
 if project is not None:assert a['project']==project
 return a['project']
def clear():
 press('Narzędzia i ustawienia');press('Wyczyść historię rozmowy');press('Wyczyść');wait_for(lambda r:True if not history() else None,timeout=35)
 if not exact(ET.fromstring(dump()),STD):press('Czat')
 wait_for(lambda r:exact(r,STD),timeout=35);assert not history()
def select_project():
 # Test-only initial URI lands in exact synthetic folder; real provider grant.
 assert adb('shell','readlink','-f','/sdcard/Documents').strip()==b'/storage/emulated/0/Documents'
 assert adb('shell','sh','-c','test ! -e /sdcard/Documents/BobQA; echo $?').strip()==b'0'
 adb('shell','mkdir',ROOT)
 assert adb('shell','readlink','-f',ROOT).strip()==b'/storage/emulated/0/Documents/BobQA'
 for name,raw in FILES.items():
  f=OUT/name;f.write_bytes(raw);adb('push',str(f),ROOT+'/'+name);assert adb('exec-out','cat',ROOT+'/'+name)==raw
 press('Projekt: wybierz folder')
 r=ET.fromstring(dump());wait_for(lambda x:True if owner() in PICKERS and any(n.get('package') in PICKERS and n.get('text')=='BobQA' for n in x.iter('node')) else None,timeout=35)
 press('USE THIS FOLDER',PICKERS);press('ALLOW',PICKERS);wait_text('Projekt: BobQA')
 assert prefs().find("string[@name='tree']") is not None
 wait_for(lambda r:exact(r,STD),timeout=35)
def verify_project():
 assert sorted(adb('shell','find',ROOT,'-type','f').decode().splitlines())==sorted(ROOT+'/'+k for k in FILES)
 assert all(adb('exec-out','cat',ROOT+'/'+k)==raw for k,raw in FILES.items())
def main():
 # Disable guest network before first app launch. No app special permission,
 # model service, semantic provider injection or public task.
 adb('shell','cmd','connectivity','airplane-mode','enable');adb('shell','svc','wifi','disable');adb('shell','svc','data','disable')
 assert adb('shell','settings','get','global','airplane_mode_on').strip()==b'1'
 start();assert not history() and not media();clean()
 public_before=set(adb('shell','find','/sdcard/Download','/sdcard/Documents','-type','f').decode().splitlines())
 proof=[]
 for c in CASES[:4]:
  if history():clear()
  g,q,t=c['goal'],c['turn'],c['follow']
  r=send(g,NOTICE);project=assertroot(r,g,g,'needs_design',0)
  r=send(q,IDLE);assert ascii_text(g) in r['content'] and NOTICE in r['content'];assertroot(r,g,q,'idle_status077',1,project)
  if c['id']=='P02':
   before=history();adb('shell','am','force-stop',P);start();assert history()==before and anchor(history()[-1])==anchor(r);wait_text(IDLE);clean()
   print('PASS actual force-stop/restart exact retained status pair, no replay',flush=True)
  r=send(t,'Nadal chodzi o polecenie:');assert ascii_text(g) in r['content'] and NOTICE in r['content'];assertroot(r,g,t,'needs_design',2,project)
  assert len(history())==6;proof.append({'id':c['id'],'goal_sha':anchor(r)['goal_sha'],'status_visible':True,'exact_no_output':True,'followup_root':True});print('PASS native status '+c['id'],flush=True)
 clear()
 c=CASES[4];send(c['goal'],NOTICE);send(c['turn'],'Zaczynamy od nowa');r=send(c['follow'],'Nie mam',visible_expected='Nie mam');assert anchor(r) is None and ascii_text(c['goal']) not in r['content'];print('PASS actual context reset holds old root',flush=True)
 clear()
 c=CASES[5];send(c['goal'],NOTICE);send(c['turn'],'= 77');r=send(c['follow'],'Ostatnie obliczenie');assert anchor(r) is None;print('PASS independent calculator status supersedes old root',flush=True)
 clear()
 c=CASES[6];r=send(c['goal'],NOTICE);assert anchor(r)['project']=='none';before=history();select_project();assert history()==before;verify_project()
 r=send(c['turn'],IDLE);assert anchor(r) is None and ascii_text(c['goal']) not in r['content'];print('PASS actual SAF project owner change holds previous root',flush=True)
 clear()
 c=CASES[7];r=send(PREP,'Przygotowałem ograniczoną poprawkę');draft=prefs().find("string[@name='local_patch_draft']");assert draft is not None and draft.text
 send(c['goal'],NOTICE)
 r=send(c['turn'],'Poprawka: Price.py');assert not anchor(r) and 'Samo sprawdzenie stanu niczego nie zapisuje ani nie uruchamia.' in r['content']
 current=prefs().find("string[@name='local_patch_draft']");assert current is not None and current.text==draft.text
 verify_project();clean();assert set(adb('shell','find','/sdcard/Download','/sdcard/Documents','-type','f').decode().splitlines())==public_before|{ROOT+'/'+k for k in FILES};print('PASS actual unrelated pending patch conserved, no project write',flush=True)
 (OUT/'status-proof.json').write_text(json.dumps({'actual_visible_positive':proof,'controls':['reset','new_calculator','foreign_saf_owner','pending_patch'],'restart_exact':True,'media_count':len(media()),'project_files_unchanged':True,'local_only_each_turn':True,'guest_airplane_mode':True,'running_ui_not_exercised':True},ensure_ascii=False,sort_keys=True))
 print('PASS actual native status continuity 4/4 plus reset/new goal/foreign owner/pending peer/restart; no source or media writes',flush=True)
if __name__=='__main__':
 try:main()
 except Exception as e:
  code=type(e).__name__ if type(e).__name__ in ('AssertionError','RuntimeError','TimeoutExpired','CalledProcessError','ValueError','KeyError','ParseError') else 'OTHER'
  print('HOLD native status '+code,flush=True)
  raise SystemExit(1) from None
