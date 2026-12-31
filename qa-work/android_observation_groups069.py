"""Actual Android shared-artifact observations and durable checkpoint."""
import time,os,json,re,xml.etree.ElementTree as ET,sys,unicodedata,hashlib
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT,verify_project
from android_input065 import send_exact
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bob-python'))
from observation_groups_fixture069 import FILES,UI_STEPS
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1';assert adb('get-serialno').startswith(b'emulator-')
pkg='pl.localagent.ai.bob';folder='/sdcard/Documents/BobQA/'
adb('shell','mkdir','-p',folder)
def put(n,b):
 f=OUT/n;f.write_bytes(b);adb('push',str(f),folder+n)
for n,b in FILES.items():put(n,b)
adb('shell','rm','-f',folder+'Brak.wav')
adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');time.sleep(8)
for attempt in range(4):
 root=ET.fromstring(dump())
 if any('documentsui' in n.get('package','') for n in root.iter('node')):break
 tap(node('Projekt:'));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
def prefs():return ET.fromstring(adb('exec-out','run-as',pkg,'cat','shared_prefs/private_agent.xml'))
def stored():
 p=prefs();return {k:json.loads(e.text) for k in ('local_goal_checkpoint068','goal_flow_scope068') if (e:=p.find("string[@name='"+k+"']")) is not None}
def checkpoint():return stored()['local_goal_checkpoint068']
def ascii_text(q):return ''.join(c for c in unicodedata.normalize('NFKD',q.replace('ł','l').replace('Ł','L')) if not unicodedata.combining(c))
def reveal(text):
 for i in range(12):
  root=ET.fromstring(dump());found=next((x for x in reversed(list(root.iter('node'))) if text in x.get('text','')),None)
  if found is not None:return found
  scroll=next(x for x in root.iter('node') if x.get('class')=='android.widget.ScrollView');a,b,c,d=map(int,re.findall(r'\d+',scroll.get('bounds','')));x=(a+c)//2
  start,end=(d-30,b+30) if i<6 else (b+30,d-30)
  adb('shell','input','swipe',str(x),str(start),str(x),str(end),'450');time.sleep(1)
 capture('grouped069-unrevealed');raise RuntimeError('Missing actual chat text')
digest=hashlib.sha256(FILES['Baner.png']).hexdigest()
for i,(q,e) in enumerate(UI_STEPS):
 if i==5:put('Brak.wav',b'bad')
 if i==6:
  put('Brak.wav',FILES['Nagranie.wav']);adb('shell','am','force-stop',pkg);adb('shell','am','start','-W','-n',pkg+'/pl.localagent.ai.MainActivity');time.sleep(8);verify_project()
 typed=ascii_text(q);send_exact(typed);last_turn(e,submitted=typed);reveal(e);capture(f'grouped069-{i}')
 a=json.loads(prefs().find("string[@name='chat_history']").text)[-1]['content']
 if i==0:assert stored()=={} and 'PNG:' not in a and 'SHA-256 (' not in a
 if i in (1,2):
  assert all(x in a for x in ('1. Baner.png','2. Baner.png','3. Nagranie.wav','PNG: 320 × 200',digest,'WAV PCM 16-bit:'))
  done=stored();cp=checkpoint();assert cp['phase']=='done' and cp['next']==3
  assert digest in cp['reports'][1]['result']['message']
 if i in (3,4):assert stored()==done and 'PNG:' not in a and 'SHA-256 (' not in a
 if i==5:assert checkpoint()['phase']=='blocked' and checkpoint()['next']==2;prefix=checkpoint()['reports'][:2]
 if i==6:assert checkpoint()['phase']=='done' and checkpoint()['next']==3 and checkpoint()['reports'][:2]==prefix;replayed=stored()
 if i in (7,8):assert stored()==replayed
 if i==9:assert checkpoint()['phase']=='done' and checkpoint()['next']==2 and digest in a and '1. Baner.png' in a and '2. Baner.png' in a;single=stored()
 if i==10:assert stored()==single and 'PNG:' not in a and 'WAV PCM' not in a
 print('PASS actual Android grouped observation',i,e,flush=True)
assert {n:adb('exec-out','cat',folder+n) for n in FILES}==FILES and adb('exec-out','cat',folder+'Brak.wav')==FILES['Nagranie.wav']
