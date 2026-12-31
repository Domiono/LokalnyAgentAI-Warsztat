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
from source_dates_fixture065 import Q,FOLLOW,EXPECTED,URLS
send(Q,"Sprawdziłem publiczne strony","sourcedates065-search")
r=send(FOLLOW,EXPECTED,"sourcedates065-dates")
assert "niejednoznaczna deklaracja (2026-01-01, 2026-01-02)" in r["content"] and "2030" not in r["content"],r
assert r["anchor"]["sources"]==URLS,r
r=send("Kiedy opublikowano S2?","niejednoznaczna deklaracja","sourcedates065-selected")
assert EXPECTED not in r["content"],r
log=adb("logcat","-d","-s","BobSourceDatesQA:I").decode()
assert log.count("search Silnik Beta")==1,log
for url in URLS:assert log.count("read "+url)==1,log
print("PASS Android actual chat: declared publication/update metadata, conflicting dates, no repeat search or read",flush=True)
