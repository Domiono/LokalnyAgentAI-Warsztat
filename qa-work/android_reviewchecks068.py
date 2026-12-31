"""Actual disposable Android conversation and approval hold, synthetic files only."""
import time,os,json,re,xml.etree.ElementTree as ET,unicodedata,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from review_checks_fixture068 import *
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,body in FILES.items():
 f=OUT/name;f.write_bytes(body);adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text):
 for turn in range(20):
  root=ET.fromstring(dump())
  found=next((x for x in reversed(list(root.iter("node"))) if text in x.get("text","")),None)
  if found is not None:return found
  scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  y1,y2=(b+30,d-30) if turn<10 else (d-30,b+30)
  adb("shell","input","swipe",str(x),str(y1),str(x),str(y2),"450");time.sleep(1)
 capture("unrevealed");raise AssertionError("Missing actual chat reply")
def history():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
def send(q,expected,label):
 typed="".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c));assert typed.isascii()
 send_exact(typed);reveal(expected);last_turn(expected,submitted=typed);capture(label);return history()[-1]
for attempt in range(4):
 root=ET.fromstring(dump())
 if any("documentsui" in n.get("package","") for n in root.iter("node")):break
 tap(node("Projekt:"));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None)))
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)))
node("Projekt: BobQA")
send(GOAL,"po 4/4","reviewchecks068-proposal")
for k,v in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+k)==v
row=send(REVIEW,"utracone 3","reviewchecks068-regression")
assert "oczekiwano 82, obecnie 82, po zmianie 122" in row["content"] and "invoice.py:1 korzysta z rates.py" in row["content"]
before=len(history());tap(reveal("Zapisz poprawkę"))
modal=wait_for(lambda root:next((v for v in root.iter("node") if v.get("resource-id")=="android:id/button1" and v.get("text","").lower()=="zapisz"),None));tap(modal)
expected="Zatrzymałem zapis: ta poprawka powoduje potwierdzoną utratę"
for _ in range(90):
 rows=history()
 if len(rows)>before and rows[-1].get("role")=="assistant":
  assert expected in rows[-1]["content"],rows[-1];break
 time.sleep(1)
else:raise AssertionError("Approval did not append an assistant response")
reveal(expected);capture("reviewchecks068-held")
for k,v in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+k)==v
print("PASS Android UI: natural local proposal, multi-file independent tests, exact regression explanation, actual approval held and original bytes preserved",flush=True)
