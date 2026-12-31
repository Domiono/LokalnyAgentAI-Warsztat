"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from symptom_clarify_fixture066 import FILES,TASK,EXPECTED,SEED,REPLY
from natural_chat import fold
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
send(SEED,"Zapamiętałem testy dla","symptomclarify066-seed",False)
def saved():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return ET.fromstring(raw).find("string[@name='saved_math_cases059']").text
memory=saved()
send(fold(TASK),"Jaki powinien być wynik dla 2 i 3?","symptomclarify066-question",False)
f=OUT/"Caller-modified.py";f.write_bytes(b"pass");adb("push",str(f),"/sdcard/Documents/BobQA/Caller.py")
send(fold(REPLY),"Projekt, dowody lub zapisane próby zmieniły się","symptomclarify066-stale",False)
assert saved()==memory and adb("exec-out","cat","/sdcard/Documents/BobQA/Price.py")==FILES["Price.py"]
adb("push",str(OUT/"Caller.py"),"/sdcard/Documents/BobQA/Caller.py")
send(fold(TASK),"Jaki powinien być wynik dla 2 i 3?","symptomclarify066-question2",False)
send(fold(REPLY),"po zmianie 4/4","symptomclarify066-proposal",False)
assert saved()!=memory and adb("exec-out","cat","/sdcard/Documents/BobQA/Price.py")==FILES["Price.py"]
tap(reveal("Zapisz poprawkę"));modal=wait_for(lambda root:next((v for v in root.iter("node") if v.get("resource-id")=="android:id/button1" and v.get("text","").lower()=="zapisz"),None));tap(modal)
reveal("Zapisano Price.py");capture("symptomclarify066-saved")
assert adb("exec-out","cat","/sdcard/Documents/BobQA/Price.py")==EXPECTED
print("PASS Android UI: natural symptom clarification, stale scope holds test memory, valid natural numeric feedback adds fourth case, exact approved bytes",flush=True)
