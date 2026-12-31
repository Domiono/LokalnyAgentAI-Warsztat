"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from coding_goal_fixture068 import *
Q=PRICE_GOAL
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,body in FILES.items():
 f=OUT/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(body);adb("shell","mkdir","-p","/sdcard/Documents/BobQA/"+str(Path(name).parent));adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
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

def send(q,expected,label,preview=True):
 send_text(q);reveal(expected);last_turn(expected,submitted=q);capture(label)
 row=history()[-1]
 if preview:
  assert row.get("anchor",{}).get("kind")=="local_blender",row
  image=row.get("image","");assert re.fullmatch(r"[a-zA-Z0-9._-]+",image),row
  png=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+image)
  assert png.startswith(b"\x89PNG\r\n\x1a\n") and len(png)>1000
  (OUT/(label+"-preview.png")).write_bytes(png)
  return row["anchor"]["recipe"]
 return row
for attempt in range(4):
 root=ET.fromstring(dump())
 if any("documentsui" in n.get("package","") for n in root.iter("node")):break
 tap(node("Projekt:"));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None)))
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)))
node("Projekt: BobQA")
send(READ_GOAL,"Zakończyłem analizę bez przygotowania zapisu","codinggoal068-readonly",False)
for name,body in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)==body
r=send(PRICE_GOAL,"po 4/4","codinggoal068-price",False)
assert "test_checkout.py: 1/4" in r["content"]
for name,body in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)==body
def approval_result(before,expected,label):
 # Approval must append a fresh assistant turn. History inspection is strictly
 # confined to our disposable emulator; never accept an earlier matching bubble.
 for _ in range(90):
  rows=history()
  if len(rows)>before:
   row=rows[-1]
   if row.get("role")=="assistant":
    assert expected in row.get("content",""),f"Unexpected actual approval reply: {row.get('content')}"
    break
  time.sleep(1)
 else:raise AssertionError("Approval did not append a response")
 for _ in range(12):
  tree=ET.fromstring(dump())
  if any(expected in n.get("text","") for n in tree.iter("node")):
   capture(label);return
  scroll=next(n for n in tree.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-30),str(x),str(b+30),"450");time.sleep(1)
 capture(label+"-not-visible");raise AssertionError("Verified latest approval reply not visible in chat")
def approve():
 tap(reveal("Zapisz poprawkę"))
 modal=wait_for(lambda root:next((v for v in root.iter("node") if v.get("resource-id")=="android:id/button1" and v.get("text","").lower()=="zapisz"),None));tap(modal)
changed=OUT/"changed-test.py";changed.write_bytes(ASSERTS+b"\n# change\n")
adb("push",str(changed),"/sdcard/Documents/BobQA/test_checkout.py")
turns=len(history());approve();approval_result(turns,"Projekt, dowody lub testy zmieniły się","codinggoal068-stale")
assert adb("exec-out","cat","/sdcard/Documents/BobQA/checkout.py")==PRICE
adb("push",str(OUT/"test_checkout.py"),"/sdcard/Documents/BobQA/test_checkout.py")
time.sleep(2);turns=len(history());approve();approval_result(turns,"Zapisano checkout.py","codinggoal068-price-saved")
assert adb("exec-out","cat","/sdcard/Documents/BobQA/checkout.py")==PRICE_EXPECTED
r=send(GATE_GOAL,"po 4/4","codinggoal068-gate",False)
assert "vip_access.cases.csv: 2/4" in r["content"]
assert adb("exec-out","cat","/sdcard/Documents/BobQA/vip_access.py")==GATE
turns=len(history());approve();approval_result(turns,"Zapisano vip_access.py","codinggoal068-gate-saved")
assert adb("exec-out","cat","/sdcard/Documents/BobQA/vip_access.py")==GATE_EXPECTED
assert adb("exec-out","cat","/sdcard/Documents/BobQA/test_checkout.py")==ASSERTS
assert adb("exec-out","cat","/sdcard/Documents/BobQA/vip_access.cases.csv")==CASES
print("PASS Android natural goals: read-only, assert-derived repair, stale held, typed CSV repair, exact approved bytes",flush=True)
