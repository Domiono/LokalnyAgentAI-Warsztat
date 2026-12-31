"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from project_import_fixture065 import TASK,FILES
from natural_chat import fold
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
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
assert adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def private(*a):return adb("shell","run-as",pkg,*a)
FILES.update({f"fixture{i:02}.py":"# Synthetic audit file\n" for i in range(60-len(FILES))})
assert len(FILES)==60
for name,body in FILES.items():
 f=OUT/"case"/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(body.encode("utf-8"))
 adb("shell","mkdir","-p","/sdcard/Documents/BobQA/"+str(Path(name).parent))
 adb("push",str(f),"/sdcard/Documents/BobQA/"+name)

def metrics(old):
 until=time.monotonic()+15
 while time.monotonic()<until:
  logs=adb("logcat","-d","-s","BobAuditQA:I").decode()
  found=re.findall(r"old="+str(old).lower()+r" queries=(\d+) rows=(\d+) directReads=(\d+) ms=(\d+)",logs)
  if found:return tuple(map(int,found[-1]))
  time.sleep(.2)
 raise AssertionError(logs)
private("mkdir","-p","files");private("touch","files/qa-audit068","files/qa-audit-old068")
adb("logcat","-c")
try:
 before=send(fold(TASK),"braki w widocznym pakiecie: 3","importaudit068-before",False)
 m1=metrics(True);private("rm","-f","files/qa-audit-old068")
 prior_count=len(history())
 send_text(fold(TASK));m2=metrics(False)
 for _ in range(40):
  current=history()
  if len(current)==prior_count+2 and current[-2]["content"]==fold(TASK) and current[-1]["role"]=="assistant":break
  time.sleep(.25)
 else:raise AssertionError("fresh audit response never appended")
 after=current[-1];reveal("braki w widocznym pakiecie: 3");last_turn("braki w widocznym pakiecie: 3",submitted=fold(TASK));capture("importaudit068-after")
 assert before["content"]==after["content"],(before,after)
 assert m1[0]>=120 and m2[0]*3<m1[0] and m2[1]*3<m1[1] and m2[2]==120,(m1,m2)
 for name,body in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)==body.encode("utf-8")
 adb("logcat","-c");private("touch","files/qa-audit-pressure068")
 stopped=send(fold(TASK),"system zgłasza bardzo mało wolnego RAM-u","importaudit068-pressure",False)
 m3=metrics(False);assert m3[2]==1,m3
 assert "braki w widocznym pakiecie" not in stopped["content"]
 print("Actual SAF provider queries, cursor rows, direct reads, elapsed milliseconds:",m1,m2,"pressure",m3)
 print("PASS actual Android UI: same report exact, 120 fresh byte reads, >3x fewer SAF provider queries and delivered rows, synthetic pressure stops after one read.")
finally:
 private("rm","-f","files/qa-audit068","files/qa-audit-old068","files/qa-audit-pressure068")
