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
from feed_research_fixture067 import Q,FOLLOW_ASCII,EXPECTED,SELECTED,READS,FEED,BODY
r=send(Q,"nie odczytałem artykułu","feedresearch067-first")
r=send(FOLLOW_ASCII,EXPECTED,"feedresearch067-follow")
assert r["anchor"]["sources"]==SELECTED and BODY[1] in r["content"] and BODY[3] in r["content"] and BODY[2] not in r["content"],r
unknown=adb("logcat","-d","-s","BobWebGroup04067QA:I").decode()
assert "unexpected " not in unknown,unknown
log=adb("logcat","-d","-s","BobFeedResearch067QA:I").decode()
assert "search " not in log and log.count("feed "+FEED)==1 and log.count("read ")==3,log
for url in READS:assert log.count("read "+url)==1,log
print("PASS Android actual chat: actual topical article reads from stored feed, no metadata-only claim",flush=True)
