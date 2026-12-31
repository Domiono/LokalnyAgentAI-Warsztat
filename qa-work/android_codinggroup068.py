"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from coding_group_fixture068 import FILES,GOAL,READ,EXPECTED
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
 import unicodedata
 typed="".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
 assert typed.isascii();send_text(typed);reveal(expected);last_turn(expected,submitted=typed);capture(label)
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
send(READ,"przed 2/12, po 12/12","codinggroup068-readonly",False)
send(GOAL,"przed 2/12, po 12/12","codinggroup068-proposal",False)
assert "Każda pojedyncza zmiana" in history()[-1]["content"]
for k,v in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+k)==v
def approval(expected,label):
 turns=len(history())
 tap(reveal("Zapisz poprawkę"))
 modal=wait_for(lambda root:next((v for v in root.iter("node") if v.get("resource-id")=="android:id/button1" and v.get("text","").lower()=="zapisz grupę"),None));tap(modal)
 for _ in range(90):
  rows=history()
  if len(rows)>turns and rows[-1].get("role")=="assistant":
   assert expected in rows[-1]["content"],rows[-1];break
  time.sleep(1)
 else:raise AssertionError("Group approval did not append fresh response")
 reveal(expected);capture(label)
changed=OUT/"test_checkout-changed.py";changed.write_bytes(FILES["test_checkout.py"]+b"# changed\n");adb("push",str(changed),"/sdcard/Documents/BobQA/test_checkout.py")
approval("dowody lub testy całej pary","codinggroup068-stale")
for k in EXPECTED:assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+k)==FILES[k]
adb("push",str(OUT/"test_checkout.py"),"/sdcard/Documents/BobQA/test_checkout.py")
approval("Po odczycie zapisanych plików wspólny wynik: 12/12","codinggroup068-saved")
for k,v in {**FILES,**EXPECTED}.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+k)==v
print("PASS Android UI: natural goal, combined independent caller tests, actual stale held, exact approved pair and post-write 12/12",flush=True)
