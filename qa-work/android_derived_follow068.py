"""Actual disposable Android SAF project, source and output bytes verified."""
import time,os,json,re,xml.etree.ElementTree as ET,hashlib,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bob-python'))
from derived_follow_fixture068 import RAW,STEPS,MUTATIONS,pixels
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
first=small=final=saved=None
for i,(q,e) in enumerate(STEPS):
 for name,raw in MUTATIONS.get(i,{}).items():
  f=OUT/("mutated-"+name);f.write_bytes(raw);adb('push',str(f),'/sdcard/Documents/BobQA/'+name)
 send_exact(q);reveal(e);last_turn(e,submitted=q);capture(f'derivedfollow068-{i}')
 if i==0:first=read('mini.png');assert decode_opaque(first)==(128,64,pixels(128));saved=cp()
 if i in (1,2):
  assert cp()==saved and b'mini_64px_2.png' not in adb('shell','ls','/sdcard/Documents/BobQA')
 if i==3:
  small=read('mini_64px_2.png');assert decode_opaque(small)==(64,32,pixels(64));assert cp()['spec']['source_sha']==hashlib.sha256(first).hexdigest();(OUT/'derivedfollow068-output.png').write_bytes(small)
 if i==4:
  final=read('najmniejsza.png');assert decode_opaque(final)==(32,16,pixels(32));saved=cp();assert saved['spec']['source_sha']==hashlib.sha256(small).hexdigest() and saved['spec']['output_sha']==hashlib.sha256(final).hexdigest()
 if i==5:assert cp()==saved and read('najmniejsza.png')==final
 if i==6:assert cp()==saved
 if i==8:assert b'stale.png' not in adb('shell','ls','/sdcard/Documents/BobQA') and read('fresh.png')==b'tampered'
assert read('grafika.png')==RAW and read('mini.png')==first and read('mini_64px_2.png')==small and read('mini_64px.png')==b'existing collision'
print('PASS actual Android SAF contextual PNG follow-up, proposal/confirmation, exact output SHA/pixels, collision/drift hold',flush=True)
