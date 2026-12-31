"""Actual Android paired role lesson, fresh source values and durable restart."""
import time,os,json,re,xml.etree.ElementTree as ET,sys,hashlib,unicodedata
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT,verify_project
from android_input065 import send_exact as send_text
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bob-python'))
from portable_role_fixture069 import *
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1';assert adb('get-serialno').startswith(b'emulator-')
adb('shell','mkdir','-p','/sdcard/Documents/BobQA')
def put(n,b):
 f=OUT/n;f.write_bytes(b);adb('push',str(f),'/sdcard/Documents/BobQA/'+n)
for n,b in DEST.items():put(n,b)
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
 capture('portable-role-unrevealed');raise RuntimeError('Missing actual chat text')
code=python_export()
def send_ui(q,e,i):
 send_text(q);reveal(e);last_turn(e,submitted=q);capture(f'portablerole069-{i}');p=prefs()
 return json.loads(p.find("string[@name='chat_history']").text)[-1]['content'],p.findtext("string[@name='goal_workflow_shape068']"),p.findtext("string[@name='local_goal_checkpoint068']")
a,raw,cp=send_ui(EXPORT,'Nie mam takiego',0);assert raw is None and cp is None
a,raw,cp=send_ui(ask(code),'Kod sposobu nie jest dowodem',1);assert raw is None and cp is None
a,raw,cp=send_ui('Nie','Anulowałem',2);assert raw is None and cp is None
a,raw,cp=send_ui(ask(code),'Kod sposobu nie jest dowodem',3);assert raw is None and cp is None
put('Nowa.png',HASH_BYTES);put('Inne.json',MUTATION)
a,raw,cp=send_ui('Tak, sprawdz','3/3 ma odczyt',4);assert raw is None and cp and hashlib.sha256(HASH_BYTES).hexdigest() in a and 'Powtórzone klucze w tych samych obiektach JSON: 3' in a
a,raw,cp2=send_ui(LEARN,'Zapamiętałem nazwany sposób',5);assert cp2==cp and len(json.loads(raw)['rows'])==1
a,raw2,cp2=send_ui(EXPORT,'Kod sposobu: '+CODE,6);assert raw2==raw and cp2==cp
assert python_import(extract(a))==CODE
assert {n:adb('exec-out','cat','/sdcard/Documents/BobQA/'+n) for n in DEST}=={**DEST,'Nowa.png':HASH_BYTES,'Inne.json':MUTATION}
print('PASS Android actual transferred role code from Python, fresh user-confirmed reads, local lesson, Android export reverified in fresh Python project',flush=True)
