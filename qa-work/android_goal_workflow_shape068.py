"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from goal_workflow_shape_fixture068 import FILES,STEPS,MUTATION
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
key="goal_workflow_shape068";cpkey="local_goal_checkpoint068";learned=cp=None
for i,(q,expected) in enumerate(STEPS):
 q=ascii_text(q)
 if i==2:
  adb("shell","am","force-stop","pl.localagent.ai.bob")
  adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
  from android_controls import verify_project
  verify_project()
 if i==5:
  f=OUT/"changed.json";f.write_bytes(MUTATION);adb("push",str(f),"/sdcard/Documents/BobQA/Inne.json")
 row=send(q,expected,"goalworkflowshape068-"+str(i),False)
 raw=record(key);cur=record(cpkey)
 if i==0:assert raw is None;cp=cur
 if i==1:
  learned=raw;assert learned and "Dane.csv" not in learned and "Config.json" not in learned;assert json.loads(learned)["rows"][0]["types"]==[".csv",".json"] and json.loads(learned)["rows"][0]["steps"]==[[0,"csvstructure"],[1,"json"]]
 if i in (1,2,3,4):assert cp==cur and raw==learned
 if i==5:
  cp=cur;assert "Powtórzone klucze w tych samych obiektach JSON: 3" in row["content"] and "Nowe.csv" in row["content"] and "Dane.csv" not in row["content"]
 if i==6:assert cur==cp and "z czasu wcześniejszego odczytu" in row["content"]
 if i==8:learned=raw;assert json.loads(learned)["rows"][0]["mode"]=="dimensions" and json.loads(learned)["rows"][0]["steps"]==[[0,"png"],[1,"glb"]];cp=cur
 if i==9:assert cur==cp and "metadane GLB" not in row["content"]
 if i==10:assert "metadane GLB" not in row["content"]
 if i>=11:assert json.loads(raw)["rows"]==[]
assert {name:adb("exec-out","cat","/sdcard/Documents/BobQA/"+name) for name in FILES}=={**FILES,"Inne.json":MUTATION}
print("PASS Android actual learned type-role workflow, restart, fresh new inputs, erase",flush=True)
