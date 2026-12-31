"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
FILES={}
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
from writing_revision_fixture066 import DRAFT,P1,P2,P3,Q1,Q2,QB,Q3,MIXED
import writing_revision066 as w
# ASCII input matches the fixture's actual keyboard constraints. We verify the exact bytes typed.
R1="Nad ranem Lena zabrala kota do domu. Od tej pory razem ogladali wschody slonca."
R2="Lena szla wzdluz jeziora, gdy w oddali zamigotalo tajemnicze swiatlo starej latarni."
V1="\n\n".join((P1,P2,R1));V2="\n\n".join((R2,P2,R1))
send("Tekst do redakcji: "+P1,P1,"writingrevision066-draft",False)
send('Dodaj na koncu tekstu "'+P2+'"',P2,"writingrevision066-append1",False)
row=send('Dodaj na koncu tekstu "'+P3+'"',P3,"writingrevision066-append2",False);assert row["content"]==DRAFT
send(Q1,w.MODEL_HOLD,"writingrevision066-model-hold",False)
row=send("Zmien zakonczenie na: "+R1,R1,"writingrevision066-last",False);assert row["content"]==V1
send(Q2,w.MODEL_HOLD,"writingrevision066-model-hold2",False)
row=send("Zmien pierwszy akapit na: "+R2,R2,"writingrevision066-first",False);assert row["content"]==V2
send(QB,w.MODEL_HOLD,"writingrevision066-held",False)
send(MIXED,w.BLOCKED,"writingrevision066-mixed",False)
send(Q3,w.MODEL_HOLD,"writingrevision066-whole-held",False)
for i,expected in enumerate((V1,DRAFT)):
 row=send("Cofnij zmiane tekstu",expected.split("\n\n")[0],"writingrevision066-undo"+str(i),False);assert row["content"]==expected
print("PASS Android UI: natural scoped user-supplied paragraph rewrite, untouched bytes exact, unsupported model requests held, undo",flush=True)
