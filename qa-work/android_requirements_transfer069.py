"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from requirements_transfer_fixture069 import *
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
f=OUT/"cost.py";f.write_bytes(OLD);adb("push",str(f),"/sdcard/Documents/BobQA/cost.py")
f=OUT/"total.py";f.write_bytes(DEST);adb("push",str(f),"/sdcard/Documents/BobQA/total.py")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text):
 # Latest messages/approval actions are at the bottom, not above the current view.
 # First inspect the live UI, then scroll toward newest, then a short reverse scan
 # for long text bubbles near the bottom. Never infer visibility from prefs.
 for toward_newest,attempts in ((True,8),(False,4)):
  for _ in range(attempts):
   root=ET.fromstring(dump())
   found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","")),None)
   if found is not None:return found
   scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
   a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
   top=b+max(35,(d-b)//8);bottom=d-max(35,(d-b)//8)
   adb("shell","input","swipe",str(x),str(bottom if toward_newest else top),str(x),str(top if toward_newest else bottom),"450");time.sleep(1)
 (OUT/"unrevealed-last-turn.json").write_text(json.dumps(history()[-3:],ensure_ascii=False,indent=2))
 capture("unrevealed");raise RuntimeError("Missing actual chat text; see exact synthetic last-turn log")
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 entry=ET.fromstring(raw).find("string[@name='chat_history']")
 # Before the first async prefs write, no chat_history entry exists yet.
 # Return empty only for that state; await_reply must still prove exact new response.
 return [] if entry is None else json.loads(entry.text or "[]")
from android_input065 import send_exact as send_text
def await_reply(expected,submitted=None,before=None):
 # A fast read-only task can finish while the input IME is hiding and before
 # UIAutomator exposes the newly laid-out bubble. Wait for the exact actual
 # synthetic chat record, then separately verify the visible UI.
 deadline=time.monotonic()+60
 while time.monotonic()<deadline:
  rows=history()
  if rows and rows[-1].get("role")=="assistant" and expected in rows[-1].get("content",""):
   if (submitted is None or len(rows)>=2 and rows[-2].get("role")=="user" and rows[-2].get("content")==submitted) and (before is None or rows!=before):
    return
  time.sleep(.5)
 (OUT/"unexpected-last-turn.json").write_text(json.dumps(history()[-4:],ensure_ascii=False,indent=2))
 capture("unexpected-last-turn");raise RuntimeError("Actual saved synthetic reply did not match; see exact last-turn log")
def send(q,expected,label,preview=True):
 send_text(q);await_reply(expected,submitted=q);reveal(expected);last_turn(expected,submitted=q);capture(label)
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
 before=history();tap(modal);await_reply(expected,before=before);reveal(expected)
send(SAVE,"Zaliczone 0/3","requirementstransfer069-source-tests",False)
send(REPAIR,"po zmianie 3/3","requirementstransfer069-source-proposal",False)
assert current("cost.py")==OLD
approve("Zapisano cost.py");assert current("cost.py")==FIXED
send(LEARN,"ponownie zaliczyła 3/3","requirementstransfer069-learned",False)
send(COPY,"Nie skopiowałem sprawdzonych testów","requirementstransfer069-before",False)
send(TRANSFER,"Nie przeniosłem sprawdzonej naprawy","requirementstransfer069-no-independent",False)
send(INHERIT,"odziedziczonych przykładach: 0/3","requirementstransfer069-copy",False)
assert current("cost.py")==FIXED and current("total.py")==DEST
send(INHERIT,"0 nowych zapisanych prób","requirementstransfer069-identical",False)
adb("shell","am","force-stop","pl.localagent.ai.bob")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
node("Projekt: BobQA")
send(RUN,"Zaliczone 0/3","requirementstransfer069-persist",False)
send(TRANSFER,"Nie przeniosłem sprawdzonej naprawy","requirementstransfer069-still-inherited",False)
assert current("cost.py")==FIXED and current("total.py")==DEST
print("PASS Android native inherited source tests to verified earlier bug sibling, no write and no independent proof",flush=True)
