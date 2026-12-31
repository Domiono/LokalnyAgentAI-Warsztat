"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from negative_lesson_fixture065 import *
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,data in (("cost.py",OLD),("Tests.csv",FAIL_CSV)):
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
send(SAVE,"Zaliczone 0/3","negativelesson065-tests")
send(REPAIR,"po zmianie 3/3","negativelesson065-proposal")
assert adb("exec-out","cat","/sdcard/Documents/BobQA/cost.py")==OLD
rejected=send(REJECT,"Odrzuciłem poprawkę i zapamiętałem","negativelesson065-learned")
assert "regresje 2" in rejected["content"]
adb("shell","am","force-stop","pl.localagent.ai.bob")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
node("Projekt: BobQA")
send(REPAIR,"Nie powtarzam propozycji","negativelesson065-blocked")
adb("shell","rm","/sdcard/Documents/BobQA/Tests.csv")
send(REPAIR,"nie mogę odczytać tego samego pliku dowodowego","negativelesson065-unavailable")
f=OUT/"Tests.csv";f.write_bytes(PASS_CSV);adb("push",str(f),"/sdcard/Documents/BobQA/Tests.csv")
send(REPAIR,"po zmianie 3/3","negativelesson065-changed")
send(REJECT,"Nie zapisałem odrzucenia","negativelesson065-passnotrejected")
reveal("Zapisz poprawkę")
send(CLEAR,"Usunąłem pamięć","negativelesson065-cleared")
assert adb("exec-out","cat","/sdcard/Documents/BobQA/cost.py")==OLD
assert adb("exec-out","cat","/sdcard/Documents/BobQA/Tests.csv")==PASS_CSV
print("PASS Android UI: explicit reject with 2 regressions, blocked repeat after restart, changed CSV permits proposal, passing proposal not rejected, memory clear",flush=True)
