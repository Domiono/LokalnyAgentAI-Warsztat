"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from read_adaptation_fixture068 import *
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,data in FILES.items():
 f=OUT/name;f.write_bytes(data);adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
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
def send(q,expected,label,submitted=None):
 send_text(q);reveal(expected);last_turn(expected,submitted=submitted or q);capture(label)
 return history()[-1]
for attempt in range(4):
 root=ET.fromstring(dump())
 if any("documentsui" in n.get("package","") for n in root.iter("node")):break
 tap(node("Projekt:"));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None)))
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)))
node("Projekt: BobQA")
def record():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 el=ET.fromstring(raw).find("string[@name='read_feedback067']")
 return el.text if el is not None else "{}"
learned=None
for i,(q,e,submitted) in enumerate(STEPS):
 if i==15:
  adb("shell","am","force-stop","pl.localagent.ai.bob")
  adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
  from android_controls import verify_project
  verify_project()
 row=send(q,e,"readadaptation068-"+str(i),submitted)
 a=row["content"];raw=record()
 assert "sugeruję na podstawie podobnych" not in a
 if i in (12,15,17):assert "1. "+NORTH in a and "2. "+SOUTH in a
 if i==14:
  learned=raw;rows=json.loads(raw);assert len(rows)==3 and all(len(v)==7 and v[6]=="ordered068" for v in rows.values());assert "magazynu" not in raw and "Poludnie.csv" not in raw and "Suma:" not in raw
 if i in (15,16,17):assert raw==learned
 if i in (22,23,34):assert json.loads(raw)=={}
 if i==30:assert "wcześniej potwierdzony wybór" not in a and "2. "+IMPORT in a
 if i==33:
  assert "wcześniej potwierdzony wybór" in a and "Pominąłem" not in a
  rows=json.loads(raw);assert len(rows)==2 and len({v[1] for v in rows.values()})==2 and all(v[6]=="ordered068" for v in rows.values())
assert {n:adb("exec-out","cat","/sdcard/Documents/BobQA/"+n) for n in FILES}==FILES
print("PASS Android actual exact-context feedback; unseen promotion HOLD; restart and clear",flush=True)
