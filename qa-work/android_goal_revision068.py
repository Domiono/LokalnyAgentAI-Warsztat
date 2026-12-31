"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from goal_revision_fixture068 import FILES,STEPS,MUTATION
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
 return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L").replace("„",'"').replace("”",'"')) if not unicodedata.combining(c))
def checkpoint():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='local_goal_checkpoint068']").text)
def record(key):
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 el=ET.fromstring(raw).find("string[@name='"+key+"']")
 return el.text if el is not None else None
cpkey="local_goal_checkpoint068";scopekey="goal_flow_scope068";old=scope=new=None
for i,(q,expected) in enumerate(STEPS):
 q=ascii_text(q)
 if i==5:
  adb("shell","am","force-stop","pl.localagent.ai.bob")
  adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
  from android_controls import verify_project
  verify_project()
  f=OUT/"changed.png";f.write_bytes(MUTATION);adb("push",str(f),"/sdcard/Documents/BobQA/Obraz2.png")
 if i==9:adb("shell","rm","/sdcard/Documents/BobQA/Obraz2.png")
 row=send(q,expected,"goalrevision068-"+str(i),False)
 cp=json.loads(record(cpkey));sc=json.loads(record(scopekey))
 if i in (0,7):old=cp;scope=sc;assert old["phase"]=="blocked" and old["next"]==1
 if i in (1,2,3,4,8,9):assert cp==old and sc==scope
 if i==5:
  new=cp;assert new["reports"][0]==old["reports"][0] and new["id"]==old["id"] and new["attempts"]==old["attempts"]+1 and new["plan_sha"]!=old["plan_sha"]==scope["plan_sha068"] and sc["plan_sha068"]==new["plan_sha"]
  assert "PNG: 96 × 48 pikseli" in row["content"] and "dotyczą wcześniejszego odczytu" in row["content"]
 if i==6:assert cp==new and "z czasu wcześniejszego odczytu" in row["content"]
assert {n:adb("exec-out","cat","/sdcard/Documents/BobQA/"+n) for n in FILES if n!="Obraz2.png"}=={n:b for n,b in FILES.items() if n!="Obraz2.png"}
assert b"Obraz2.png" not in adb("shell","ls","/sdcard/Documents/BobQA")
print("PASS Android exact partial-plan revision, retained prefix, fresh suffix, restart and stale hold",flush=True)
