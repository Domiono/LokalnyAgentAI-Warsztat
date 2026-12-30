import os,re,subprocess,time,xml.etree.ElementTree as ET
from pathlib import Path
OUT=Path('result');OUT.mkdir(exist_ok=True)
def adb(*a,timeout=40):return subprocess.check_output(['adb',*a],timeout=timeout)
def dump():
 adb('shell','uiautomator','dump','/sdcard/bob-ui.xml',timeout=40)
 return adb('shell','cat','/sdcard/bob-ui.xml').decode('utf-8','replace')
launcher_dialog_dismissed=False
def wait_for(predicate,timeout=120):
 global launcher_dialog_dismissed
 until=time.monotonic()+timeout;last=''
 while time.monotonic()<until:
  try:
   last=dump();root=ET.fromstring(last)
   if not launcher_dialog_dismissed and any("Pixel Launcher isn't responding" in n.get('text','') for n in root.iter('node')):
    close=next((n for n in root.iter('node') if n.get('text','')=='Close app'),None)
    if close is not None:
     (OUT/'launcher-anr.xml').write_text(last);tap(close);launcher_dialog_dismissed=True;time.sleep(5);continue
   v=predicate(root)
   if v is not None and v is not False:return v
  except Exception:pass
  time.sleep(2)
 (OUT/'last-ui.xml').write_text(last)
 try:(OUT/'last-screen.png').write_bytes(adb('exec-out','screencap','-p'))
 except Exception:pass
 (OUT/'grounded-errors.log').write_bytes(adb('logcat','-d','-s','BobGrounded:W'))
 raise RuntimeError('Expected UI not found')
def node(text):return wait_for(lambda r:next((n for n in r.iter('node') if text in n.get('text','') or text in n.get('content-desc','')),None))
def tap(n):
 a,b,c,d=map(int,re.findall(r'\d+',n.get('bounds','')));assert c>a and d>b;adb('shell','input','tap',str((a+c)//2),str((b+d)//2))
def capture(name):
 xml=dump();(OUT/(name+'.xml')).write_text(xml);(OUT/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
def send_text(value):
 import shlex
 for attempt in range(3):
  chat=wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText'),None));tap(chat)
  if attempt:
   adb('shell','input','keyevent','KEYCODE_MOVE_END')
   adb('shell','input','keyevent',*(['67']*(len(value)+10)));time.sleep(.6)
  for i in range(0,len(value),12):
   adb('shell','input','text',shlex.quote(value[i:i+12].replace(' ','%s')));time.sleep(.6)
  try:
   wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text','')==value),None),timeout=10)
   tap(node('↑'));return
  except Exception:
   capture('input-retry-'+str(attempt))
 raise RuntimeError('Could not enter exact test request')
def reveal(text):
 for _ in range(8):
  root=ET.fromstring(dump())
  found=next((n for n in root.iter('node') if text in n.get('text','')),None)
  if found is not None:return found
  scroll=next(n for n in root.iter('node') if n.get('class')=='android.widget.ScrollView')
  a,b,c,d=map(int,re.findall(r'\d+',scroll.get('bounds','')));assert d-b>100
  x=(a+c)//2;adb('shell','input','swipe',str(x),str(b+30),str(x),str(d-30),'450');time.sleep(1)
 capture('unrevealed');raise RuntimeError('Missing actual chat text: '+text)
import hashlib,json
adb('shell','mkdir','-p','/sdcard/Documents/BobQA')
adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity')
time.sleep(8)
# The emulator is disposable; the folder picker only selects a synthetic project.
for attempt in range(4):
 root=ET.fromstring(dump())
 if any('documentsui' in n.get('package','') for n in root.iter('node')):break
 tap(node('Projekt:'));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None)))
tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None)))
node('Projekt: BobQA')
capture('before-recipe')
send_text('Wymodeluj lokalnie drewniana lawke 130x55x83 cm')
reveal('130 × 55 × 83 cm')
capture('recipe-chat')
tap(reveal('Zapisz receptę 3D (JSON)'))
# Android's actual ACTION_CREATE_DOCUMENT UI; save to its default visible folder.
save=wait_for(lambda r:next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('enabled')=='true' and n.get('text','').upper() in ('SAVE','ZAPISZ')),None))
capture('recipe-save-dialog')
tap(save)
wait_for(lambda r:next((n for n in r.iter('node') if n.get('package','')=='pl.localagent.ai.bob' and 'Zapisano i sprawdzono receptę 3D.' in n.get('text','')),None))
capture('recipe-saved')
paths=adb('shell','find','/sdcard/Download','/sdcard/Documents','-name','recipe.json').decode().splitlines()
assert len(paths)==1,paths
raw=adb('exec-out','cat',paths[0])
assert 0<len(raw)<=65536
doc=json.loads(raw);assert doc['name']=='bench' and len(doc['parts'])>1 and len(doc['materials'])>0
(OUT/'recipe.json').write_bytes(raw)
(OUT/'recipe.sha256').write_text(hashlib.sha256(raw).hexdigest()+'\n',encoding='ascii')
print('PASS: actual Android chat + system document creation, exact exported recipe bytes preserved, synthetic model-free task',flush=True)
