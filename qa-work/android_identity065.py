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
from source_identity_fixture065 import Q,FOLLOW,EXPECTED,URLS,CANON,SELECTED,SITE_EXPECTED
first=send(Q,"Sprawdziłem publiczne strony","identity065-search")
assert first["anchor"]["sources"]==SELECTED and "Wspólne deklaracje pochodzenia: 1; zachowane rezerwowo: 1." in first["content"],first
r=send(FOLLOW,EXPECTED,"identity065-audit")
assert SITE_EXPECTED in r["content"] and r["anchor"]["sources"]==SELECTED,r
for i,u in enumerate(SELECTED,1):assert f"[S{i}] {u}" in r["content"],r
log=adb("logcat","-d","-s","BobIdentityQA:I").decode()
assert log.count("search Silnik Delta")==1 and CANON not in log,log
for url in URLS:assert log.count("read "+url)==1,log
assert [line.split("read ",1)[1] for line in log.splitlines() if "read " in line]==URLS,log
print("PASS Android actual chat: declared canonical and publisher provenance, shared identity signal, no canonical fetch",flush=True)
