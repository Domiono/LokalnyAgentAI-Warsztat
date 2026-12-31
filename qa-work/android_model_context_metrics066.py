"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from model_context_metrics_fixture066 import Q,SECOND,QUESTIONS,verify
from model_context_metrics066 import MISSING
import unicodedata
FILES={}
import struct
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
row=send(Q,"192 trójkątów","modelmetrics066-board",False)
assert row.get("anchor",{}).get("kind")=="local_chat_history",row
archive=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",archive),row
data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+archive)
verify(data);(OUT/"modelmetrics066-actual.zip").write_bytes(data)
def ascii_text(q):
 return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
for i,(q,wanted) in enumerate(QUESTIONS):
 row=send(ascii_text(q),wanted,"modelmetrics066-"+str(i),False)
 assert row.get("anchor",{}).get("archive")==archive,row
row=send(SECOND,"192 trójkątów","modelmetrics066-replacement",False);second=row["archive"];assert second!=archive
row=send("Jakie ma wymiary?","125.00 × 10.00 × 85.00 cm","modelmetrics066-replacement-dims",False)
assert row.get("anchor",{}).get("archive")==second,row
send("Oblicz 1+1","= 2","modelmetrics066-new-topic",False)
send("Ile trojkatow ma ten model?",MISSING,"modelmetrics066-unscoped",False)
print("PASS Android UI: generated GLB contextual metrics chain and new result binding; unrelated topic held",flush=True)
