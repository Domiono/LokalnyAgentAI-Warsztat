"""Actual Android paired role lesson, fresh source values and durable restart."""
import time,os,json,re,xml.etree.ElementTree as ET,sys,hashlib,unicodedata
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT,verify_project
from android_input065 import send_exact as send_text
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bob-python'))
from named_role_fixture069 import FILES,STEPS,MUTATION,HASH_BYTES,verify
from goal_workflow_shape068 import verified_shape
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
 capture('paired-reuse-unrevealed');raise RuntimeError('Missing actual chat text')
proof={}
for i,(q,e) in enumerate(STEPS):
 if i==4:
  adb('shell','am','force-stop','pl.localagent.ai.bob');adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(8);verify_project()
 if i==9:put('Nowa.png',HASH_BYTES);put('Inne.json',MUTATION)
 typed=unicodedata.normalize("NFKD",q.translate(str.maketrans({"ł":"l","Ł":"L"}))).encode("ascii","ignore").decode("ascii");assert typed and typed.isascii()
 send_text(typed);reveal(e);last_turn(e,submitted=typed);capture(f'namedrole069-{i}');p=prefs();a=json.loads(p.find("string[@name='chat_history']").text)[-1]['content'];raw=p.findtext("string[@name='goal_workflow_shape068']");cur=p.findtext("string[@name='local_goal_checkpoint068']")
 verify(i,a,raw,cur,proof)
 print('PASS Android actual named role',i,e,flush=True)
assert {n:adb('exec-out','cat','/sdcard/Documents/BobQA/'+n) for n in FILES}=={**FILES,'Nowa.png':HASH_BYTES,'Inne.json':MUTATION}
