"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from assetrepair_fixture061 import FILES,EXPECTED,SCRIPT
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,body in FILES.items():
 f=OUT/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(body);adb("shell","mkdir","-p","/sdcard/Documents/BobQA/"+str(Path(name).parent));adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
adb("shell","mkdir","-p","/sdcard/Documents/BobQA/duplicate")
adb("push",str(OUT/"textures/icon.png"),"/sdcard/Documents/BobQA/duplicate/icon.png")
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
def send_text(q):
 # The first run's keyboard transposed letters and the old multi-key-event
 # clearing did not erase the entire field. Use Select All via real Android
 # keyboard events and verify the exact entered text before tapping Send.
 def field(r):return next((n for n in r.iter("node") if n.get("class")=="android.widget.EditText"),None)
 for attempt in range(4):
  edit=wait_for(field);tap(edit);time.sleep(.8)
  adb("shell","input","keycombination","113","29")
  adb("shell","input","keyevent","67");time.sleep(.5)
  current=wait_for(field).get("text","")
  if current not in ("","Napisz wiadomość"):
   # Explicit separate key events, never concatenated Android keyevent list.
   adb("shell","input","keyevent","123")
   for _ in range(len(current)+4):adb("shell","input","keyevent","67")
   time.sleep(.6)
  try:
   wait_for(lambda r: field(r) if field(r) is not None and field(r).get("text","") in ("","Napisz wiadomość") else None,timeout=8)
   # Send each character with injected key delay; this is intentionally slow
   # but reliable and tests the actual text input, not a bypass of chat.
   for char in q:
    adb("shell","input","text",shlex.quote("%s" if char==" " else char))
    time.sleep(.10)
   wait_for(lambda r: field(r) if field(r) is not None and field(r).get("text")==q else None,timeout=10)
   tap(node("↑"));return
  except Exception:
   capture("input_retry_"+str(attempt))
 raise RuntimeError("Unable to enter exact request on emulator")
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
def current():return adb("exec-out","cat","/sdcard/Documents/BobQA/controller.gd")
send("Zapamietaj ostatnia poprawke jako doswiadczenie","Nie zapisałem doświadczenia","learnpatch-none",False)
adb("shell","rm","/sdcard/Documents/BobQA/duplicate/icon.png")
send("Napraw brakujacy zasob w skrypcie controller.gd","res://old/icon.png → res://textures/icon.png","learnpatch-proposal",False)
tap(reveal("Zapisz poprawkę"))
modal=wait_for(lambda root:next((v for v in root.iter("node") if v.get("resource-id")=="android:id/button1" and v.get("text","").lower()=="zapisz"),None));tap(modal)
reveal("Zapisano controller.gd");assert current()==EXPECTED
changed=OUT/"changed.gd";changed.write_bytes(EXPECTED+b"# changed\n");adb("push",str(changed),"/sdcard/Documents/BobQA/controller.gd")
send("Zapamietaj ostatnia poprawke jako doswiadczenie","Nie zapisałem doświadczenia","learnpatch-stale",False)
changed.write_bytes(EXPECTED);adb("push",str(changed),"/sdcard/Documents/BobQA/controller.gd")
send("Zapamietaj ostatnia poprawke jako doswiadczenie","Zapisałem lokalne doświadczenie","learnpatch-saved",False)
send("Zapamietaj ostatnia poprawke jako doswiadczenie","To sprawdzone doświadczenie jest już zapisane","learnpatch-duplicate",False)
send("Pokaz sprawdzone rozwiazania dla Godot","Godot: brakujący zasób","learnpatch-recall",False)
send("Pokaz dowod rozwiazania 1","Nie uruchomiono Godot","learnpatch-proof",False)
raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
rows=json.loads(ET.fromstring(raw).find("string[@name='lessons']").text)
assert len(rows)==1 and rows[0]["evidence"]["source"]=="Verified Godot resource edit"
encoded=json.dumps(rows,ensure_ascii=False)
assert "controller.gd" not in encoded and "icon.png" not in encoded
(OUT/"lesson.json").write_text(encoded,encoding="utf-8");assert current()==EXPECTED
adb("shell","am","force-stop","pl.localagent.ai.bob");adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(5)
send("Pokaz sprawdzone rozwiazania dla Godot","Godot: brakujący zasób","learnpatch-restart",False)
print("PASS Android actual chat: generic verified local lesson, stale held, no private paths, no duplication, recall and proof after restart",flush=True)
