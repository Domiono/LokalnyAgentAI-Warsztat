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
from provider_failure_fixture068 import *
r=send(Q,ERROR_NOTE,"providerfailure068-dns");assert r["anchor"]["sources"]==[] and "DO_NOT_DISPLAY_PRIVATE_ERROR" not in r["content"],r
r=send(TECH,TECH_NOTE,"providerfailure068-limit");assert r["anchor"]["sources"]==[] and "DO_NOT_DISPLAY_PRIVATE_ERROR" not in r["content"],r
r=send(CHALLENGE,BODY,"providerfailure068-scope");assert r["anchor"]["sources"]==[CHALLENGE_PAGE] and "Wyniki tylko z polskiej Wikipedii" in r["content"],r
send_text(STOP_Q);deadline=time.monotonic()+15
while time.monotonic()<deadline:
 log=adb("logcat","-d","-s","BobProviderFailure068QA:I").decode()
 if "specialized github "+STOP_QUERY in log:break
 time.sleep(.2)
else:raise RuntimeError("Missing second provider")
reveal("Przerwij odczyt");tap(node("Przerwij odczyt"))
reveal("Odczyt przerwany.");last_turn("Odczyt przerwany.",submitted=STOP_Q);capture("providerfailure068-stopped")
log=adb("logcat","-d","-s","BobProviderFailure068QA:I").decode()
assert log.count("general ")==4 and log.count("specialized ")==5 and log.count("read ")==1 and "specialized wiki "+STOP_QUERY not in log,log
print("PASS Android actual chat: DNS and limit/provider failure diagnostics, restricted challenge fallback, stop before next provider",flush=True)
