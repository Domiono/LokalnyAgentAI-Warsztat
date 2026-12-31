"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from project_vocabulary_fixture065 import *
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,data in (("Player.gd",OLD),("Other.gd",OTHER)):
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
send(SAVE,"Nauczyłem się nazwy modułu","vocabulary065-saved")
adb("shell","am","force-stop","pl.localagent.ai.bob")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
node("Projekt: BobQA")
result=send(RANGE,"2: var speed = 5","vocabulary065-range")
assert "Rozpoznałem moduł sterowanie gracza: Player.gd" in result["content"] and "position" not in result["content"]
send(NEXT,"4:     position.x += speed","vocabulary065-followup")
f=OUT/"Player.gd";f.write_bytes(CHANGED);adb("push",str(f),"/sdcard/Documents/BobQA/Player.gd")
result=send(READ,"speed = 7","vocabulary065-fresh")
assert "Plik zmienił się od nadania nazwy" in result["content"]
adb("shell","rm","/sdcard/Documents/BobQA/Player.gd");adb("push",str(f),"/sdcard/Documents/BobQA/PlayerNew.gd")
send(READ,"Nie szukam zamiennika","vocabulary065-missing")
send(REPLACE,"Nauczyłem się nazwy modułu","vocabulary065-replaced")
send(READ,"speed = 9","vocabulary065-other")
send(REMOVE,"Usunąłem nazwę modułu","vocabulary065-drop")
send(READ,"Nie znam tej nazwy modułu","vocabulary065-deleted")
assert adb("exec-out","cat","/sdcard/Documents/BobQA/PlayerNew.gd")==CHANGED
assert adb("exec-out","cat","/sdcard/Documents/BobQA/Other.gd")==OTHER
print("PASS Android UI: persistent user project vocabulary routes normal line read and contextual followup; changed source, missing hold, explicit rebind/drop",flush=True)
