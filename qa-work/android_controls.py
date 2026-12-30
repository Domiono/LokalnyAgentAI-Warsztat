"""UIAutomator smoke tests on a disposable Android 35 device. Only synthetic requests."""
import sys,json,tempfile
from pathlib import Path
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
