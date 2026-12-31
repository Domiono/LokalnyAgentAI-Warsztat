"""Actual Android paired role lesson, fresh source values and durable restart."""
import time,os,json,re,xml.etree.ElementTree as ET,sys,hashlib
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT,verify_project
from android_input065 import send_exact as send_text
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bob-python'))
from paired_reuse_fixture069 import FILES,STEPS,MUTATION,HASH_BYTES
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
for i,(q,e) in enumerate(STEPS):
 if i==2:
  adb('shell','am','force-stop','pl.localagent.ai.bob');adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(8);verify_project()
 if i==4:put('Nowa.png',HASH_BYTES);put('Inne.json',MUTATION)
 send_text(q);reveal(e);last_turn(e,submitted=q);capture(f'pairedreuse069-{i}');p=prefs();a=json.loads(p.find("string[@name='chat_history']").text)[-1]['content'];raw=p.findtext("string[@name='goal_workflow_shape068']");cur=p.findtext("string[@name='local_goal_checkpoint068']")
 if i==0:assert raw is None and 'SHA-256 (' in a and 'GLB: potwierdzone wymiary' in a;cp=cur
 if i==1:
  learned=raw;row=json.loads(raw)['rows'][0];assert row['mode']=='paired' and row['steps']==[[0,'hash'],[1,'json'],[2,'glb']] and verified_shape(row) and 'Logo.png' not in raw and 'ModelA.glb' not in raw and hashlib.sha256(FILES['Logo.png']).hexdigest() not in raw
 if i in (1,2,3):assert cur==cp and raw==learned
 if i==3:assert all(x in a for x in ('sumę SHA-256','powtarzające się klucze JSON','wymiary lokalnych siatek GLB','Niczego jeszcze nie odczytałem')) and 'SHA-256 (' not in a
 if i==4:assert hashlib.sha256(HASH_BYTES).hexdigest() in a and 'Powtórzone klucze w tych samych obiektach JSON: 3' in a and 'GLB: potwierdzone wymiary' in a and 'Logo.png' not in a and 'PNG:' not in a and 'GLB 2.0:' not in a;cp=cur
 if i==5:assert cur==cp
 if i in (6,7):assert json.loads(raw)['rows']==[] and cur==cp
 print('PASS Android actual paired reuse',i,e,flush=True)
assert {n:adb('exec-out','cat','/sdcard/Documents/BobQA/'+n) for n in FILES}=={**FILES,'Nowa.png':HASH_BYTES,'Inne.json':MUTATION}
