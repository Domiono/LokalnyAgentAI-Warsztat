"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text):
 for i in range(20):
  root=ET.fromstring(dump())
  found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  y1,y2=(b+30,d-30) if i<10 else (d-30,b+30)
  adb("shell","input","swipe",str(x),str(y1),str(x),str(y2),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing actual chat text")
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
from android_input065 import send_exact as send_text

def send(q,expected,label):
 send_text(q);reveal(expected);last_turn(expected,submitted=q);capture(label);return history()[-1]
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from research_checkpoint_fixture068 import *
send_text(Q)
deadline=time.monotonic()+15
while time.monotonic()<deadline:
 log=adb("logcat","-d","-s","BobCheckpoint068QA:I").decode()
 if "read "+URLS[1] in log:break
 time.sleep(.2)
else:raise RuntimeError("Missing second page start")
reveal("Przerwij odczyt")
tap(node("Przerwij odczyt"))
reveal(STOPPED);last_turn(STOPPED,submitted=Q);capture("checkpoint068-stopped")
r=history()[-1];assert r["anchor"]["interrupted_public068"] is True and r["anchor"]["sources"]==URLS[:1] and BODY[0] in r["content"] and BODY[1] not in r["content"],r
saved=r["anchor"]["read_sources"]
# Fully saved, not an in-flight crash. Verify raw persisted state first.
before=r["anchor"];before_content=r["content"];before_history=history()
def provider_trace():
 log=adb("logcat","-d","-s","BobCheckpoint068QA:I").decode()
 return [line for line in log.splitlines() if "search " in line or "read " in line]
trace=provider_trace();assert sum("search " in line for line in trace)==1 and sum("read " in line for line in trace)==2,trace
adb("shell","am","force-stop","pl.localagent.ai.bob")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
# Existing chat history and exact anchor are loaded from persistent storage.
assert history()==before_history,(history(),before_history)
reveal(STOPPED);capture("checkpoint-restart068-loaded")
r=send(RESUME,RESUMED,"checkpoint-restart068-offline")
assert r["anchor"]==before and r["anchor"]["read_sources"]==saved and BODY[0] in r["content"] and BODY[1] not in r["content"],r
assert provider_trace()==trace,provider_trace()
print("PASS Android actual force-stop/reopen after completed checkpoint save: exact original history/anchor restored and no new GET",flush=True)
