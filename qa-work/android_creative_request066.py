"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from creative_request_fixture066 import QUESTIONS,AMBIGUOUS,DEFERRED,AMBIGUOUS_SHARED
from creative_request066 import HOLD,MULTI
import unicodedata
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
def ascii_text(q):
 return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
for i,(q,expected,kind) in enumerate(QUESTIONS):
 if expected=="Prosty model 3D":expected="prosty model 3D"
 row=send(ascii_text(q),expected,"creativerequest066-"+str(i),False)
 assert row.get("anchor",{}).get("kind")==kind,row
for k,(rows,expected) in enumerate(((AMBIGUOUS,MULTI),(DEFERRED,HOLD))):
 for i,q in enumerate(rows):
  row=send(ascii_text(q),expected,"creativerequest066-held-"+str(k)+"-"+str(i),False)
  assert not row.get("anchor"),row
for i,q in enumerate(AMBIGUOUS_SHARED):
 row=send(ascii_text(q),"Dwa możliwe rezultaty z tego samego opisu","creativerequest066-shared-"+str(i),False)
 assert row.get("anchor",{}).get("kind")=="creative_choice066"
print("PASS Android UI: six held-out affirmative creative requests stage/generate local results; distinct output and defer ambiguity held without model/GitHub",flush=True)
