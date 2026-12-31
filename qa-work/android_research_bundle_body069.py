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
from research_bundle_body_fixture069 import *
r=send(Q,"Sprawdziłem publiczne strony","bundlebody069-initial");assert r["anchor"]["sources"]==URLS[:2],r
r=send(MORE,"Sprawdziłem publiczne strony","bundlebody069-more");assert r["anchor"]["sources"]==URLS[2:],r
r=send(BUNDLE,CONFLICT,"bundlebody069-combined");a=r["anchor"];assert a["sources"]==URLS and a["research_bundle"] and a["source_synthesis068"]["state"]=="conflicting",r
assert a["source_synthesis068"]["comparison"]["sources"]==[1,4] and all(v in r["content"] for v in NUM) and "99 kg" not in r["content"],r
for n,v in zip((0,3),NUM):
 row=a["read_sources"][n];j=row["excerpts"].index(v);assert j in row["body_indexes"] and j not in row["citation_indexes"],row
saved=a["read_sources"]
r=send(CERTAIN,CONFLICT,"bundlebody069-certainty");assert r["anchor"]["read_sources"]==saved and "To zapisany odczyt" in r["content"],r
r=send(REPORT,"Przygotowałem lokalny raport","bundlebody069-report");assert r["anchor"]["read_sources"]==saved and r["anchor"]["research_export_mode068"]=="evidence",r
log=adb("logcat","-d","-s","BobBundleBody069QA:I").decode()
assert log.count("search ")==2 and [line.split("read ",1)[1] for line in log.splitlines() if "read " in line]==URLS,log
print("PASS Android actual chat: two public rounds, 4 source bundle, non-cited body conflict across rounds, local certainty/report and no more GET",flush=True)
