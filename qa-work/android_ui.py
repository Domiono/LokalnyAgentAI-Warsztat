"""UIAutomator smoke tests on a disposable Android 35 device. Only synthetic requests."""
import sys,json,tempfile
from pathlib import Path
from scenarios import cases,fixtures,ORIGINAL,FIXED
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
adb('shell','mkdir','-p','/sdcard/Documents/BobQA')
suite=sys.argv[1]
with tempfile.TemporaryDirectory() as tmp:
    fixtures(Path(tmp),suite)
    for f in Path(tmp).iterdir():
        adb("push", str(f), "/sdcard/Documents/BobQA/"+f.name)
adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity')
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
time.sleep(8)
capture('before-picker')
for attempt in range(4):
 root=ET.fromstring(dump())
 if any('documentsui' in n.get('package','') for n in root.iter('node')):break
 tap(node('Projekt:'));time.sleep(4);capture('picker-attempt-'+str(attempt))
folder=node('BobQA');capture('saf-picker')
chooser=wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None),timeout=45)
tap(chooser)
confirmation=wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None),timeout=35)
tap(confirmation)
node('Projekt: BobQA');capture('saf-granted')

for n, row in enumerate(cases(suite)):
    value = row['input']
    assert value.isascii() and len(value)<=170 and (row['expect']!=value if row.get('exact') else row['expect'] not in value)
    send_text(value)
    try:
        # Match a displayed result, never the editable text.
        def displayed(root):
            matches=[node for node in root.iter('node') if
                     node.get("class")=="android.widget.TextView" and
                     (row['expect'] == node.get('text','') if row.get('exact') else row['expect'] in node.get('text',''))]
            return matches[-1] if matches else None
        found = wait_for(displayed, timeout=36)
    except RuntimeError:
        found = reveal(row['expect'])
    assert row['expect'] in found.get('text','')
    if row.get('exact'): assert row['expect'] == found.get('text','')
    capture(suite+'-'+str(n))
    if row.get("apply"):
        save=row["apply"]=="save"
        def disk():
            return adb("exec-out","cat","/sdcard/Documents/BobQA/Game.json")
        assert disk()==(ORIGINAL if save else FIXED)
        tap(node("Zapisz poprawkę"))
        modal=wait_for(lambda root: next((v for v in root.iter('node') if
            v.get("resource-id")=="android:id/button1" and v.get("text","").lower()==("zapisz" if save else "cofnij")),None))
        tap(modal)
        node("Zapisano Game.json" if save else "Cofnięto poprawkę w Game.json")
        assert disk()==(FIXED if save else ORIGINAL)
        print("PASS disk byte comparison",row["apply"],flush=True)
    print("PASS Android UI", suite, n, row["expect"], flush=True)
