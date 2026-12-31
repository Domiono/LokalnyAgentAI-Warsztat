"""Actual disposable Android native UI for duplicate-filename preference."""
import time,os,json,re,xml.etree.ElementTree as ET,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT,verify_project
from android_input065 import send_exact as send_text
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bob-python'))
from file_choice_memory_fixture069 import *
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1';assert adb('get-serialno').startswith(b'emulator-')
adb('shell','mkdir','-p','/sdcard/Documents/BobQA')
def put(n,b):
 f=OUT/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b);adb('shell','mkdir','-p','/sdcard/Documents/BobQA/'+str(Path(n).parent).replace('\\','/'));adb('push',str(f),'/sdcard/Documents/BobQA/'+n)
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
 for newer,attempts in ((True,8),(False,4)):
  for _ in range(attempts):
   root=ET.fromstring(dump());found=next((x for x in reversed(list(root.iter("node"))) if text in x.get("text","")),None)
   if found is not None:return found
   scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView");a,b,c,d=map(int,re.findall(r'\d+',scroll.get('bounds','')));x=(a+c)//2
   top=b+max(35,(d-b)//8);bottom=d-max(35,(d-b)//8)
   adb('shell','input','swipe',str(x),str(bottom if newer else top),str(x),str(top if newer else bottom),'450');time.sleep(1)
 (OUT/'filechoice069-unrevealed-history.json').write_text(prefs().findtext("string[@name='chat_history']"))
 capture('filechoice069-unrevealed');raise RuntimeError('Missing actual chat text')
proof={}
for i,(q,e) in enumerate(STEPS):
 if i==3:
  adb('shell','am','force-stop','pl.localagent.ai.bob');adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(8);verify_project()
 if i==6:put('c/settings.json',b'{}')
 send_text(q);reveal(e);last_turn(e,submitted=q);capture(f'filechoice069-{i}');p=prefs()
 answer=json.loads(p.find("string[@name='chat_history']").text)[-1]['content'];verify(i,answer,p.findtext("string[@name='file_choice_memory069']"),proof)
 assert {n:adb('exec-out','cat','/sdcard/Documents/BobQA/'+n) for n in FILES}==FILES
 print('PASS Android actual file-choice memory',i,e,flush=True)
