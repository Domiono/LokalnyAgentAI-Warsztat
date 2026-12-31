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
 for newer,attempts in ((True,8),(False,4)):
  for _ in range(attempts):
   root=ET.fromstring(dump())
   found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","")),None)
   if found is not None:return found
   scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
   a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
   top=b+max(35,(d-b)//8);bottom=d-max(35,(d-b)//8)
   adb("shell","input","swipe",str(x),str(bottom if newer else top),str(x),str(top if newer else bottom),"450");time.sleep(1)
 (OUT/"reject069-unrevealed-history.json").write_text(json.dumps(history()[-4:],ensure_ascii=False,indent=2))
 capture("unrevealed");raise RuntimeError("Missing actual chat text")
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
from android_input065 import send_exact as send_text

def send(q,expected,label,submitted=None):
 send_text(q);reveal(expected);last_turn(expected,submitted=submitted or q);capture(label);return history()[-1]
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from source_rejection_fixture069 import *
def log():
 return [x.split("BobReject069QA: ",1)[1] for x in adb("logcat","-d","-s","BobReject069QA:I","*:S").decode().splitlines() if "BobReject069QA: " in x]
def raw():
 root=ET.fromstring(adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml"))
 return root.findtext("string[@name='source_rejection069']")
assert URLS[0] in send(SEARCH,URLS[1],"reject069-start")["content"]
seen=log();send(REJECT,"Zapamiętałem odrzucenie","reject069-save");assert log()==seen
assert URLS[0] in raw() and Q not in raw() and "obsluguje format" not in raw()
assert URLS[0] not in send(REPEAT,URLS[1],"reject069-repeat")["content"]
assert log()[len(seen):]==["search "+Q,"read "+URLS[1]]
adb("shell","am","force-stop","pl.localagent.ai.bob")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
seen=log();send(OTHER_REPEAT,"Nie mam aktywnych odrzuconych","reject069-other");assert log()==seen
assert URLS[0] not in send(EXPLICIT,URLS[1],"reject069-explicit")["content"];assert log()[len(seen):]==["search "+Q,"read "+URLS[1]]
send(CLEAR,"Usunąłem odrzucenia","reject069-clear");assert json.loads(raw())=={}
seen=log();send(EXPLICIT,"Nie mam aktywnych odrzuconych","reject069-missing");assert log()==seen
assert URLS[0] in send(SEARCH,URLS[1],"reject069-normal")["content"]
print("PASS Android public source rejection saved exact question, fresh exclusion, other topic holds, clear",flush=True)
