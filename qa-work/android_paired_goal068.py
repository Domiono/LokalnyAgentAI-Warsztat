"""Actual Android paired goal and local checkpoint, disposable emulator only."""
import time,os,json,re,xml.etree.ElementTree as ET,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT,verify_project
from android_input065 import send_exact as send_text
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bob-python'))
from paired_goal_fixture068 import FILES,STEPS
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1';assert adb('get-serialno').startswith(b'emulator-')
adb('shell','mkdir','-p','/sdcard/Documents/BobQA')
def put(n,b):
 f=OUT/n;f.write_bytes(b);adb('push',str(f),'/sdcard/Documents/BobQA/'+n)
for n,b in FILES.items():put(n,b)
adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(8)
for attempt in range(4):
 root=ET.fromstring(dump())
 if any('documentsui' in n.get('package','') for n in root.iter('node')):break
 tap(node('Projekt:'));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
def prefs():return ET.fromstring(adb('exec-out','run-as','pl.localagent.ai.bob','cat','shared_prefs/private_agent.xml'))
def stored():
 p=prefs();return {k:json.loads(e.text) for k in ('local_goal_checkpoint068','goal_flow_scope068') if (e:=p.find("string[@name='"+k+"']")) is not None}
def checkpoint():return stored()['local_goal_checkpoint068']
def reveal(text):
 for _ in range(12):
  root=ET.fromstring(dump());found=next((x for x in reversed(list(root.iter('node'))) if text in x.get('text','')),None)
  if found is not None:return found
  scroll=next(x for x in root.iter('node') if x.get('class')=='android.widget.ScrollView');a,b,c,d=map(int,re.findall(r'\d+',scroll.get('bounds','')));x=(a+c)//2;adb('shell','input','swipe',str(x),str(b+30),str(x),str(d-30),'450');time.sleep(1)
 capture('paired-unrevealed');raise RuntimeError('Missing actual chat text')
for i,(q,e) in enumerate(STEPS):
 if i==4:put('Brak.wav',b'bad')
 if i==5:
  put('Brak.wav',FILES['Dzwiek2.wav']);adb('shell','am','force-stop','pl.localagent.ai.bob');adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(8);verify_project()
 send_text(q);reveal(e);last_turn(e,submitted=q);capture(f'pairedgoal068-{i}');a=json.loads(prefs().find("string[@name='chat_history']").text)[-1]['content']
 if i==0:assert stored()=={} and 'PNG:' not in a and 'WAV PCM' not in a
 if i==1:
  assert all(x in a for x in ('CSV: separator','GLB 2.0:','WAV PCM 16-bit:')) and 'GLB: potwierdzone wymiary' not in a;done=stored();assert checkpoint()['phase']=='done' and checkpoint()['next']==3
 if i in (2,3):assert stored()==done and 'PNG:' not in a and 'Powtórzone klucze' not in a
 if i==4:assert checkpoint()['phase']=='blocked' and checkpoint()['next']==1;prefix=checkpoint()['reports'][0]
 if i==5:assert checkpoint()['phase']=='done' and checkpoint()['next']==2 and checkpoint()['reports'][0]==prefix;replayed=stored()
 if i==6:assert stored()==replayed
 if i==7:assert stored()=={}
 if i==8:shared=stored()
 if i in (9,10):assert stored()==shared and "PNG:" not in a and "SHA-256 (" not in a
 print('PASS Android actual paired goal',i,e,flush=True)
assert {n:adb('exec-out','cat','/sdcard/Documents/BobQA/'+n) for n in FILES}==FILES and adb('exec-out','cat','/sdcard/Documents/BobQA/Brak.wav')==FILES['Dzwiek2.wav']
