"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from repair_transfer_fixture067 import *
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
f=OUT/"cost.py";f.write_bytes(OLD);adb("push",str(f),"/sdcard/Documents/BobQA/cost.py")
f=OUT/"total.py";f.write_bytes(DEST);adb("push",str(f),"/sdcard/Documents/BobQA/total.py")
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
def current(name):return adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)
def rewrite(name,data):
 f=OUT/("rewrite-"+name);f.write_bytes(data);adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
def approve(expected):
 tap(reveal("Zapisz poprawkę"))
 modal=wait_for(lambda root:next((v for v in root.iter("node") if v.get("resource-id")=="android:id/button1" and v.get("text","").lower()=="zapisz"),None))
 tap(modal);reveal(expected)
send(SAVE,"Zaliczone 0/3","repairtransfer067-source-tests",False)
send(REPAIR,"po zmianie 3/3","repairtransfer067-source-proposal",False)
assert current("cost.py")==OLD
approve("Zapisano cost.py");assert current("cost.py")==FIXED
send(LEARN,"ponownie zaliczyła 3/3","repairtransfer067-learned",False)
send(SAME_TEST,"Zaliczone 0/3","repairtransfer067-same-tests",False)
send(TRANSFER,"Nie przeniosłem sprawdzonej naprawy","repairtransfer067-independent-held",False)
send("Usun zapisane testy w total.py","Usunąłem","repairtransfer067-clear-target",False)
send(DEST_TEST,"Zaliczone 0/3","repairtransfer067-target-tests",False)
send(TRANSFER,"Drugi plik: przed 0/3, po 3/3","repairtransfer067-proposal",False)
assert current("total.py")==DEST
approve("Zapisano total.py");assert current("total.py")==DEST_FIXED and current("cost.py")==FIXED
rewrite("total.py",DEST)
send(TRANSFER,"Drugi plik: przed 0/3, po 3/3","repairtransfer067-again",False)
rewrite("cost.py",FIXED.replace(b" + 7",b" + 8"))
approve("Zmieniono testy, plik lub projekt")
assert current("total.py")==DEST
capture("repairtransfer067-stale-approval")
print("PASS Android UI: learned arithmetic edit transfers to renamed function with distinct tests, explicit approval and stale-source guard",flush=True)
