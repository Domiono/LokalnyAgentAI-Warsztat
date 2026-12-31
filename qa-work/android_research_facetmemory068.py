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
from research_facetmemory_fixture068 import Q,MISS,EXPECTED,URLS,QUERY,QUERY2,BODY
r=send(Q,"Sprawdziłem publiczne strony","facetmemory068-first");assert r["anchor"]["sources"]==URLS[:1],r
r=send("A jaka jest licencja?",EXPECTED,"facetmemory068-reuse");assert BODY[1] in r["content"] and r["anchor"]["sources"]==URLS[:1],r
r=send(MISS,"Sprawdziłem publiczne strony","facetmemory068-miss");assert BODY[2] in r["content"] and r["anchor"]["sources"]==URLS[1:],r
r=send("A jaka jest licencja?",EXPECTED,"facetmemory068-back");assert BODY[1] in r["content"] and r["anchor"]["sources"]==URLS[:1],r
r=send(MISS,EXPECTED,"facetmemory068-again");assert BODY[2] in r["content"] and r["anchor"]["sources"]==URLS[1:],r
log=adb("logcat","-d","-s","BobFacetMemory068QA:I").decode()
assert sum(line.endswith("search "+QUERY) for line in log.splitlines())==1 and sum(line.endswith("search "+QUERY2) for line in log.splitlines())==1 and log.count("read ")==2,log
print("PASS Android actual chat: switching back through two actual saved captures avoids further GET",flush=True)
