"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from goal_flow_fixture068 import FILES,STEPS
import unicodedata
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
def ascii_text(q):
 return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
def checkpoint():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='local_goal_checkpoint068']").text)
prefix=None
for i,(q,expected) in enumerate(STEPS):
 if i==8:
  f=OUT/"FixedBroken.png";f.write_bytes(FILES["Obraz.png"]);adb("push",str(f),"/sdcard/Documents/BobQA/Broken.png")
 if i==12:
  f=OUT/"FixedBroken.json";f.write_bytes(FILES["Config.json"]);adb("push",str(f),"/sdcard/Documents/BobQA/Broken.json")
 row=send(q,expected,"goalflow068-"+str(i),False)
 if i==4:assert "PNG: 320" not in row["content"]
 if i==5:assert "b/duplicate.png" in row["content"] and "sub/unique.png" in row["content"]
 if i in (6,11):
  if i==11:assert "wynik powtórzeń niepotwierdzony" in row["content"]
  cp=checkpoint();assert cp["phase"]=="blocked" and cp["next"]==1;prefix=cp["reports"][0]
 if i in (8,12):
  cp=checkpoint();assert cp["phase"]=="done" and cp["next"]==2 and cp["reports"][0]==prefix
assert adb("exec-out","cat","/sdcard/Documents/BobQA/Broken.png")==FILES["Obraz.png"]
assert adb("exec-out","cat","/sdcard/Documents/BobQA/Broken.json")==FILES["Config.json"]
assert {name:adb("exec-out","cat","/sdcard/Documents/BobQA/"+name) for name in FILES if name not in ("Broken.png","Broken.json")}=={name:b for name,b in FILES.items() if name not in ("Broken.png","Broken.json")}
print("PASS Android actual goal workflow with verified prefix, retry, no data changes",flush=True)
