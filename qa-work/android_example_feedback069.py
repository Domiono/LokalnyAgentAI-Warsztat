"""Actual Android paired role lesson, fresh source values and durable restart."""
import time,os,json,re,xml.etree.ElementTree as ET,sys,hashlib
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT,verify_project
from android_input065 import send_exact as send_text
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bob-python'))
from example_feedback_fixture069 import FILES,STEPS,SRC,verify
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
def reveal(text):
 for _ in range(12):
  root=ET.fromstring(dump());found=next((x for x in reversed(list(root.iter('node'))) if text in x.get('text','')),None)
  if found is not None:return found
  scroll=next(x for x in root.iter('node') if x.get('class')=='android.widget.ScrollView');a,b,c,d=map(int,re.findall(r'\d+',scroll.get('bounds','')));x=(a+c)//2;adb('shell','input','swipe',str(x),str(b+30),str(x),str(d-30),'450');time.sleep(1)
 capture('active-test-unrevealed');raise RuntimeError('Missing actual chat text')
proof={}
for i,(q,e) in enumerate(STEPS):
 if i==7:put('g.py',SRC+b'\n')
 send_text(q);reveal(e);last_turn(e,submitted=q);capture(f'examplefeedback069-{i}');p=prefs()
 answer=json.loads(p.find("string[@name='chat_history']").text)[-1]['content'];verify(i,answer,p.findtext("string[@name='saved_math_cases059']"),proof)
 assert adb('exec-out','cat','/sdcard/Documents/BobQA/f.py')==SRC
 assert adb('exec-out','cat','/sdcard/Documents/BobQA/g.py')==(SRC+b'\n' if i==7 else SRC)
 print('PASS Android actual example correction',i,e,flush=True)
