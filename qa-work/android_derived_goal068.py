"""Actual disposable Android SAF project, source and output bytes verified."""
import time,os,json,re,xml.etree.ElementTree as ET,hashlib,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bob-python'))
from derived_goal_fixture068 import RAW,STEPS,EXPECTED_RGB
from image_palette055 import decode_opaque
from android_input065 import send_exact
adb('shell','mkdir','-p','/sdcard/Documents/BobQA');f=OUT/'grafika.png';f.write_bytes(RAW);adb('push',str(f),'/sdcard/Documents/BobQA/grafika.png')
adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity');time.sleep(8)
for attempt in range(4):
 root=ET.fromstring(dump())
 if any('documentsui' in n.get('package','') for n in root.iter('node')):break
 tap(node('Projekt:'));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)));node('Projekt: BobQA')
def reveal(text):
 for _ in range(10):
  root=ET.fromstring(dump());found=next((n for n in reversed(list(root.iter('node'))) if text in n.get('text','')),None)
  if found is not None:return found
  scroll=next(n for n in root.iter('node') if n.get('class')=='android.widget.ScrollView');a,b,c,d=map(int,re.findall(r'\d+',scroll.get('bounds','')));x=(a+c)//2;adb('shell','input','swipe',str(x),str(b+30),str(x),str(d-30),'450');time.sleep(1)
 capture('missing-derived');raise RuntimeError('Missing actual chat text')
def cp():
 raw=adb('exec-out','run-as','pl.localagent.ai.bob','cat','shared_prefs/private_agent.xml');el=ET.fromstring(raw).find("string[@name='local_artifact_receipt068']");return None if el is None else json.loads(el.text)
def read(name):return adb('exec-out','cat','/sdcard/Documents/BobQA/'+name)
first=saved=None
for i,(q,e) in enumerate(STEPS):
 if i==4:
  f=OUT/'tampered.bin';f.write_bytes(b'tampered');adb('push',str(f),'/sdcard/Documents/BobQA/mini.png')
 send_exact(q);reveal(e);last_turn(e,submitted=q);capture(f'derivedgoal068-{i}')
 if i==0:
  first=read('mini.png');assert decode_opaque(first)==(64,32,EXPECTED_RGB);saved=cp();assert saved['phase']=='verified' and saved['spec']['output_sha']==hashlib.sha256(first).hexdigest();(OUT/'derivedgoal068-output.png').write_bytes(first)
 if i in (1,2,3):assert read('mini.png')==first and cp()==saved
 if i in (4,5):assert read('mini.png')==b'tampered' and cp()['phase']=='blocked'
 if i==6:assert cp() is None and read('mini.png')==b'tampered'
 if i==7:
  out=read('druga.png');assert decode_opaque(out)==(64,32,EXPECTED_RGB);assert cp()['spec']['output_sha']==hashlib.sha256(out).hexdigest()
assert read('grafika.png')==RAW
print('PASS actual Android SAF derived goal, exact pixels/source/hash, no overwrite, tamper, receipt-only discard',flush=True)
