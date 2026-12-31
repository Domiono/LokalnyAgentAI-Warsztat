"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from pending_control_fixture066 import FILES,PREP,STATUS,HOLD,CANCEL,GROUPQ,GROUPRESULT,GROUPCANCEL
from pending_control066 import HOLD as HOLD_ANSWER,NONE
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
def ask(q,expected,label):return send(ascii_text(q),expected,label,False)
ask(PREP,"Przygotowałem ograniczoną poprawkę","pendingcontrol066-patch")
ask(STATUS,"Poprawka: Price.py","pendingcontrol066-status")
ask(HOLD,HOLD_ANSWER,"pendingcontrol066-hold")
ask(CANCEL,"Odrzuciłem oczekującą propozycję: Poprawka: Price.py","pendingcontrol066-cancel")
ask(STATUS,"Nie ma bieżących oczekujących propozycji","pendingcontrol066-empty")
ask(GROUPQ,GROUPRESULT,"pendingcontrol066-group")
ask("Odrzuć poprawkę",NONE,"pendingcontrol066-wrong-type")
ask(STATUS,"Grupa poprawek: 2 plików","pendingcontrol066-group-status")
ask(GROUPCANCEL,"Odrzuciłem oczekującą propozycję: Grupa poprawek","pendingcontrol066-group-discard")
ask(STATUS,"Nie ma bieżących oczekujących propozycji","pendingcontrol066-final")
assert {name:adb("exec-out","cat","/sdcard/Documents/BobQA/"+name) for name in FILES}==FILES
if os.getenv("BOB_PENDING_REMOTE_FIXTURE")=="1":
 ask("QA synthetic pending operation","Synthetic pending GitHub plan","pendingcontrol066-remote-staged")
 ask(STATUS,"GitHub: oczekujący zapis recepty","pendingcontrol066-remote-status")
 ask("Anuluj zadanie GitHub","Odrzuciłem tylko oczekującą operację GitHub","pendingcontrol066-remote-discard")
 ask(STATUS,"Nie ma bieżących oczekujących propozycji","pendingcontrol066-remote-final")
 logs=adb("logcat","-d","-s","BobPendingQA:I","*:S").decode("utf-8","replace")
 assert "QA remote read" in logs and "QA forbidden mutation" not in logs,logs
print("PASS Android UI: actual pending patch/group status, pause, context cancel and wrong type held; original project bytes unchanged",flush=True)
