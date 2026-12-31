"""UIAutomator smoke tests on a disposable Android 35 device. Only synthetic requests."""
import sys,json,tempfile
from pathlib import Path
import os,re,subprocess,time,xml.etree.ElementTree as ET
from pathlib import Path
OUT=Path('result');OUT.mkdir(exist_ok=True)
def adb(*a,timeout=40):return subprocess.check_output(['adb',*a],timeout=timeout)
def _dump_once():
 adb('shell','uiautomator','dump','/sdcard/bob-ui.xml',timeout=40)
 return adb('shell','cat','/sdcard/bob-ui.xml').decode('utf-8','replace')
def dump():
 # Recover accidental notification/quick settings shade ONLY on disposable QA
 # emulator; always re-read actual app UI before observing any test outcome.
 xml=_dump_once()
 try:
  root=ET.fromstring(xml)
  rows=list(root.iter('node'))
  shade=any(n.get('package')=='com.android.systemui' and n.get('resource-id')=='com.android.systemui:id/legacy_window_root' for n in rows) and any(n.get('text')=='Display brightness' or n.get('content-desc','').startswith('Display brightness') for n in rows)
  if shade and os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-'):
   (OUT/'qa-shade-recovered.xml').write_text(xml)
   adb('shell','cmd','statusbar','collapse');time.sleep(2)
   xml=_dump_once()
 except (ET.ParseError,subprocess.CalledProcessError,subprocess.TimeoutExpired):pass
 return xml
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

def last_turn(expected,submitted=None,exact=False,omitted=None):
    """Only on our ephemeral emulator with disposable synthetic data.

    UIAutomator exposes only visible nodes. The request can scroll off-screen
    when the response is longer than a line. Verify the actual last pair too.
    """
    if os.getenv("BOB_DISPOSABLE_HISTORY")!="1" or not adb("get-serialno").startswith(b"emulator-"):
        raise RuntimeError("Test-only synthetic emulator required")
    for attempt in range(10):
        raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
        try:
            entry=ET.fromstring(raw).find("string[@name='chat_history']")
            items=json.loads(entry.text) if entry is not None else []
        except (ET.ParseError,ValueError):
            items=[]
        if omitted is not None:
            # Sensitive content is intentionally excluded from the journal, including
            # anchors and pending payloads. Validate the refusal and the missing request.
            assert len(omitted)>15 and omitted.isascii()
            assert omitted.encode() not in raw and b"000 000 000" not in raw
            if (items and items[-1].get("role")=="assistant" and expected in items[-1].get("content","")
                    and (len(items)==1 or items[-2].get("role")=="assistant")):
                print("PASS private request absent from Android history and preferences",flush=True)
                return "",items[-1]["content"]
            time.sleep(.5)
            continue
        if len(items)>=2 and items[-2].get("role")=="user" and items[-1].get("role")=="assistant":
            answer=items[-1].get("content","")
            if (submitted is None or submitted==items[-2].get("content")) and (
                    answer==expected if exact else expected in answer):
                return items[-2]["content"],answer
        time.sleep(.5)
    raise AssertionError("latest saved synthetic turn did not match the visible response")


def verify_project():
    # The current project may be in the compact sheet while the keyboard is visible.
    def find(root):
        entries=list(root.iter("node"))
        for n in entries:
            if n.get("text","").startswith("Projekt: BobQA"):
                return ("direct",n)
        for n in entries:
            if n.get("content-desc")=="Projekt i model rozmowy":
                return ("compact",n)
    mode,trigger=wait_for(find,timeout=35)
    if mode=="compact":
        tap(trigger)
        wait_for(lambda r:any(n.get("text","").startswith("Projekt: BobQA") for n in r.iter("node")),timeout=25)
        tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").casefold()=="zamknij"),None),timeout=25))
        wait_for(lambda r:any(n.get("class")=="android.widget.EditText" for n in r.iter("node")),timeout=25)
    print("PASS project after restart",mode,flush=True)
