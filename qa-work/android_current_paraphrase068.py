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
from current_paraphrase_fixture068 import *
for n in range(2):
 r=send(Q,NOTE,"currentpara068-version"+str(n));assert r["anchor"]["sources"]==[URLS[1],URLS[0]] and DATE[1] in r["content"] and r["anchor"]["goal_public068"]["last_step"]["status"]=="inconclusive",r
r=send(Q2,NOTE,"currentpara068-price");assert BODY[2] in r["content"],r
r=send("Ile za rok?","1200.00 PLN","currentpara068-price-calc")
r=send(Q3,NOTE,"currentpara068-lead");assert BODY[3] in r["content"],r
r=send(Q4,"Nie potwierdziłem aktualnych informacji","currentpara068-offline");assert r["anchor"]["source_synthesis068"]["state"]=="unknown",r
send(PRIV,HOLD,"currentpara068-private-held")
log=adb("logcat","-d","-s","BobCurrentParaphrase068QA:I").decode()
assert log.count("search ")==5 and log.count("read ")==6,log
for q in SEARCHES:assert log.count("search "+q)==(2 if q==SEARCHES[0] else 1),log
print("PASS Android actual chat: natural current paraphrases, fresh repeat, conditional price calculation, provider failure and privacy veto",flush=True)
