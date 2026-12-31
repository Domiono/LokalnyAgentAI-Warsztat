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
 for _ in range(10):
  root=ET.fromstring(dump())
  found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(b+30),str(x),str(d-30),"450");time.sleep(1)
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
from research_followanswer_fixture065 import Q,FOLLOW,OTHER,EXPECTED,URLS
send(Q,"Sprawdziłem publiczne strony","followanswer065-search")
r=send(FOLLOW,EXPECTED,"followanswer065-answer")
assert "[S2]" in r["content"] and "[S3]" in r["content"] and "[S1]" not in r["content"],r
assert r["anchor"]["sources"]==URLS,r
send(OTHER,"razem dopasowano 1/2","followanswer065-partial")
log=adb("logcat","-d","-s","BobFollowAnswerQA:I").decode()
assert log.count("search Silnik Gamma animacje")==1,log
for url in URLS:assert log.count("read "+url)==1,log
print("PASS Android actual chat: natural research follow-up, original citations, cross-domain body evidence, no extra web requests",flush=True)
