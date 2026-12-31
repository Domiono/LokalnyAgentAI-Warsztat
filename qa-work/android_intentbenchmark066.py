"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from intent_benchmark_fixture066 import fixture,PORT,RUN,SHOW,AUDIT,HOLD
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

def send(q,expected,label,submitted=None):
 send_text(q);reveal(expected);last_turn(expected,submitted=submitted or q);capture(label)
 return history()[-1]
with fixture() as (seen,errors):
 adb("reverse","tcp:"+str(PORT),"tcp:"+str(PORT))
 try:
  adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
  send(AUDIT,"lokalny odczyt projektu","intentbenchmark066-audit","Oceń typ zadania")
  send(HOLD,"Nie potwierdziłem jednego typu","intentbenchmark066-hold","Oceń typ zadania")
  send(SHOW,"Nie mam ukończonego","intentbenchmark066-empty")
  send(RUN,"sam model 3/18; po sprawdzeniu regułami 18/18","intentbenchmark066-first")
  send(RUN,"sam model 18/18","intentbenchmark066-second")
  send(RUN,"Nie zapisałem niepełnego wyniku","intentbenchmark066-incomplete")
  adb("shell","am","force-stop","pl.localagent.ai.bob")
  adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
  answer=send(SHOW,"sam model 18/18","intentbenchmark066-compare")
  assert "sam model 3/18" in answer["content"] and len(seen)==38 and not errors,errors
 finally:
  adb("reverse","--remove","tcp:"+str(PORT))
print("PASS Android actual UI: synthetic local model protocol, 18 Polish task choices and host audit, previous score persisted across restart; incomplete result held; no real inference claimed.",flush=True)
