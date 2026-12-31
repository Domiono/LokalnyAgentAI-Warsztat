"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from natural_chart_fixture069 import FILES,STEPS,MUTATIONS,verify_image
import unicodedata
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,body in FILES.items():
 f=OUT/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(body);adb("shell","mkdir","-p","/sdcard/Documents/BobQA/"+str(Path(name).parent));adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text):
 for attempt in range(12):
  root=ET.fromstring(dump())
  found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-30 if attempt<6 else b+30),str(x),str(b+30 if attempt<6 else d-30),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing actual chat text")
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
from android_input065 import send_exact as send_text

def send(q,expected,label):
 typed=ascii_text(q);assert typed and typed.isascii()
 send_text(typed);last_turn(expected[0],submitted=typed)
 row=history()[-1]
 for fragment in expected:assert fragment in row["content"],(q,row)
 reveal(expected[0]);capture(label)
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
saved=None;expected_files=dict(FILES)
for i,(q,expected,path) in enumerate(STEPS):
 for name,body in MUTATIONS.get(i,{}).items():
  f=OUT/("mutated-"+name);f.write_bytes(body);adb("push",str(f),"/sdcard/Documents/BobQA/"+name);expected_files[name]=body
 row=send(q,expected,"naturalchart069-"+str(i))
 if i==0:saved=checkpoint()
 else:assert saved==checkpoint(),row
 if path:
  image=row.get("image","");assert re.fullmatch(r"[a-zA-Z0-9._-]+",image),row
  assert row.get("anchor",{}).get("kind")=="natural_chart069" and row["anchor"]["path"]==path,row
  png=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+image)
  verify_image(png,i,path);(OUT/("naturalchart069-"+str(i)+"-actual.png")).write_bytes(png)
 else:assert not row.get("image"),row
assert {name:adb("exec-out","cat","/sdcard/Documents/BobQA/"+name) for name in FILES}==expected_files
print("PASS Android actual local chart dialogue, exact chart pixels and unchanged historical checkpoint",flush=True)
