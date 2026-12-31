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
from research_refresh_set_fixture069 import *
r=send(Q,CONFLICT,"refreshset069-initial")
assert r["anchor"]["sources"]==URLS and r["anchor"]["source_synthesis068"]["state"]=="conflicting",r
saved=r["anchor"]["read_sources"]
r=send(REFRESH,EXPECTED,"refreshset069-updated")
a=r["anchor"];assert a["sources"]==URLS and a["read_sources"][0]==saved[0] and a["read_sources"][1]!=saved[1],a
assert a["source_synthesis068"]["state"]=="shared" and "goal_public068" not in a and NUMERIC[1] not in str(a["read_sources"]) and "99 kg" not in str(a["read_sources"]),a
assert "Powtórzony tekst" in r["content"] and NUMERIC[0] in r["content"],r
current=a["read_sources"]
r=send(REPORT,"Przygotowałem lokalny raport","refreshset069-report");assert r["anchor"]["read_sources"]==current and r["anchor"]["research_export_mode068"]=="evidence",r
r=send(REFRESH,MISSING,"refreshset069-held");assert r["anchor"]["sources"]==URLS and r["anchor"]["read_sources"]==current,r
log=adb("logcat","-d","-s","BobRefreshSet069QA:I").decode()
assert log.count("search ")==1 and [line.split("read ",1)[1] for line in log.splitlines() if "read " in line]==URLS+[URLS[1]]*2,log
print("PASS Android actual chat: selected exact fresh source replaces only that source and recomputes evidence, local report, irrelevant read holds",flush=True)
