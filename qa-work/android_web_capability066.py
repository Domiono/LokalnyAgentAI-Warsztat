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
from web_capability_fixture066 import QUESTIONS,READ,FAILED,URL,FAIL_URL
from web_capability066 import BASE,CORRECT,TOPIC,OK,FAIL,request
import unicodedata
def ascii_text(q):
 return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
for i,q in enumerate(QUESTIONS):send(ascii_text(q),TOPIC if request(q)=="topic" else CORRECT if request(q)=="dissent" else BASE,"webcap066-"+str(i))
if os.getenv("BOB_WEB_CAPABILITY_FIXTURE")=="1":
 send(ascii_text(READ),"Odczytałem publiczną stronę","webcap066-read")
 send(ascii_text(QUESTIONS[0]),OK,"webcap066-success-context")
 send(ascii_text(QUESTIONS[1]),OK,"webcap066-success-dissent")
 send(ascii_text(FAILED),"Nie udało się odczytać","webcap066-failed")
 send(ascii_text(QUESTIONS[0]),FAIL,"webcap066-failed-context")
 send(ascii_text(QUESTIONS[1]),FAIL,"webcap066-failed-dissent")
 log=adb("logcat","-d","-s","BobWebCapabilityQA:I","*:S").decode()
 for url in (URL,FAIL_URL):assert log.count("read "+url)==1,log
print("PASS Android actual chat: capability and dissent without model; fixture evidence tested when enabled",flush=True)
