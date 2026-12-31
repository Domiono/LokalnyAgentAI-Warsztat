"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from coding_reuse_fixture068 import BOOK as FILES,CASES,expected
TASK=CASES[0][1];EXPECTED=expected(FILES,*CASES[0][2:])
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,body in FILES.items():
 f=OUT/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(body);adb("shell","mkdir","-p","/sdcard/Documents/BobQA/"+str(Path(name).parent));adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text):
 for turn in range(20):
  root=ET.fromstring(dump())
  found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(b+30 if turn<10 else d-30),str(x),str(d-30 if turn<10 else b+30),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing actual chat text")
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
from android_input065 import send_exact as send_text

def send(q,expected,label,preview=True):
 import unicodedata
 typed="".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
 assert typed and typed.isascii()
 send_text(typed);reveal(expected);last_turn(expected,submitted=typed);capture(label)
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
send("Rezerwacja nie liczy ceny, tylko sprawdź","istniejącą funkcję booking_cost","codingreuse068-readonly",False)
caller=OUT/"test_receipt.py";caller.write_text("from receipt import receipt_total\n\ndef test_receipt():\n    assert receipt_total(2,2) == 4\n")
adb("push",str(caller),"/sdcard/Documents/BobQA/test_receipt.py")
send(TASK,"własne próby","codingreuse068-caller-held",False)
assert adb("exec-out","cat","/sdcard/Documents/BobQA/booking.py")==FILES["booking.py"]
adb("shell","rm","/sdcard/Documents/BobQA/test_receipt.py");time.sleep(1)
send(TASK,"po 4/4","codingreuse068-proposal",False)
assert "Powiązane miejsca:" in history()[-1]["content"]
for k,v in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+k)==v
def approval_result(before,expected,label):
 # Approval must append a fresh assistant turn. History inspection is strictly
 # confined to our disposable emulator; never accept an earlier matching bubble.
 for _ in range(90):
  rows=history()
  if len(rows)>before:
   row=rows[-1]
   if row.get("role")=="assistant":
    assert expected in row.get("content",""),f"Unexpected actual approval reply: {row.get('content')}"
    break
  time.sleep(1)
 else:raise AssertionError("Approval did not append a response")
 for _ in range(12):
  tree=ET.fromstring(dump())
  if any(expected in n.get("text","") for n in tree.iter("node")):
   capture(label);return
  scroll=next(n for n in tree.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-30),str(x),str(b+30),"450");time.sleep(1)
 capture(label+"-not-visible");raise AssertionError("Verified latest approval reply not visible in chat")
def approve():
 tap(reveal("Zapisz poprawkę"))
 modal=wait_for(lambda root:next((v for v in root.iter("node") if v.get("resource-id")=="android:id/button1" and v.get("text","").lower()=="zapisz"),None));tap(modal)
adb("push",str(OUT/"booking_rules.py"),"/sdcard/Documents/BobQA/another_booking.py")
turns=len(history());approve();approval_result(turns,"Projekt, dowody lub testy zmieniły się","codingreuse068-stale")
assert adb("exec-out","cat","/sdcard/Documents/BobQA/booking.py")==FILES["booking.py"]
assert adb("exec-out","cat","/sdcard/Documents/BobQA/booking_rules.py")==FILES["booking_rules.py"]
assert adb("exec-out","cat","/sdcard/Documents/BobQA/another_booking.py")==FILES["booking_rules.py"]
adb("shell","rm","/sdcard/Documents/BobQA/another_booking.py")
time.sleep(2);turns=len(history());approve();approval_result(turns,"Zapisano booking.py","codingreuse068-saved")
assert adb("exec-out","cat","/sdcard/Documents/BobQA/booking.py")==EXPECTED and adb("exec-out","cat","/sdcard/Documents/BobQA/booking_rules.py")==FILES["booking_rules.py"]
send("Rezerwacja nie liczy ceny, tylko sprawdź","4/4 zaliczone","codingreuse068-recheck",False)
print("PASS Android UI: existing pure local helper delegated; 1/4 -> 4/4; ambiguity held; exact source bytes approved",flush=True)
