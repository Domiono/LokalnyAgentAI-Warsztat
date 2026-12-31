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
from research_jsondoc_fixture069 import *
r=send(Q,"Sprawdziłem publiczne strony","jsondoc069-initial");assert r["anchor"]["sources"]==[URL],r
prior=r["anchor"]["read_sources"]
r=send(BAD,"Nie potwierdziłem","jsondoc069-bad");assert r["anchor"]["read_sources"]==prior,r
r=send(DOC,EXPECTED,"jsondoc069-doc");a=r["anchor"];assert a["url"]==DOC_URL,a
fields=a["json_document069"];assert fields["fields"]==[["/enabled","boolean","true"],["/limits/maxRequests","number","128"],["/limits/ratio","number","0.125"],["/release/version","string","2.5.0"]] and fields["omitted"]==2,a
assert "fixture@example.org" not in str(a) and "SYNTHETIC_SECRET" not in str(a),a
r=send(FOLLOW,"/release/version","jsondoc069-follow");assert r["anchor"]["json_document069"]==fields and "2.5.0" in r["content"] and "/limits/maxRequests" not in r["content"],r
r=send(POINTER,"/limits/maxRequests","jsondoc069-pointer");assert r["anchor"]["json_document069"]==fields and "128" in r["content"],r
r=send(MISSING,"Nie potwierdziłem","jsondoc069-missing");assert r["anchor"]["json_document069"]==fields,r
log=adb("logcat","-d","-s","BobJSONDoc069QA:I").decode()
assert log.count("search ")==1 and [line.split("read ",1)[1] for line in log.splitlines() if "read " in line]==[URL,BAD_URL,DOC_URL],log
print("PASS Android actual chat: public JSON typed safe fields, duplicate rejection, local natural and exact path lookup, no extra GET",flush=True)
