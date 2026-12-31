"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text, toward_bottom=True):
 # Preview panel follows the entire (potentially tall) chat answer in the
 # same ScrollView; swipe UP to reach it, not down to older messages.
 # Search in both directions so an expanded panel or short viewport can
 # still expose the navigation controls. Search content-desc as well.
 for index in range(20):
  root=ET.fromstring(dump())
  found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","") or text in n.get("content-desc","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  down = toward_bottom if index<10 else not toward_bottom
  y1,y2=(d-45,b+45) if down else (b+45,d-45)
  adb("shell","input","swipe",str(x),str(y1),str(x),str(y2),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing actual chat text "+repr(text))
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
from android_input065 import send_exact as send_text

def send(q,expected,label):
 send_text(q);reveal(expected,toward_bottom=False);last_turn(expected,submitted=q);capture(label);return history()[-1]
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from preview_visual_fixture065 import Q,EXPECTED,QUERIES,READS
send(Q,EXPECTED,"previewvisual065-result")
tap(reveal("Podgląd pracy"))
reveal("Odczyt 6 z 6")
for _ in range(5):tap(reveal("Poprzednia",toward_bottom=False))
reveal("Odczyt 1 z 6")
capture("previewvisual065-history")
tap(reveal("Zobacz odczytaną stronę "+READS[0],toward_bottom=False))
node("Publiczny podgląd: "+READS[0])
capture("previewvisual065-page")
adb("shell","input","keyevent","4")
reveal("Zobacz odczytaną stronę "+READS[0],toward_bottom=False)
log=adb("logcat","-d","-s","BobPreviewVisualQA:I").decode()
for query in QUERIES:assert log.count("search "+query)==1,log
for url in READS:assert log.count("read "+url)==1,log
assert "visual "+READS[0] in log,log
print("PASS Android actual chat: six retained read events, stable paused first page, exact visual browsing action, no extra agent read",flush=True)
