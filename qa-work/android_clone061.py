"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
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
a=send("Zbuduj szkic 3D z bryly box podstawa 80x80x2 cm","Części: podstawa.","base")
b=send("Dodaj do szkicu 3D walec slupek 10x10x40 cm na czesci podstawa","Części: podstawa, slupek.","stem")
c=send("Powiel czesc slupek szkicu 3D jako prawy 20 cm w prawo","Powieliłem część slupek jako prawy","right")
d=send("Skopiuj czesc slupek szkicu 3D jako lewy 20 cm w lewo","Powieliłem część slupek jako lewy","left")
assert d["parts"][:2]==b["parts"] and d["parts"][:3]==c["parts"] and d["materials"]==b["materials"],d
assert d["parts"][2]["position"]==[.2,*b["parts"][1]["position"][1:]] and d["parts"][3]["position"]==[-.2,*b["parts"][1]["position"][1:]],d
send("Powiel czesc slupek szkicu 3D jako zly 5 cm w prawo","Nie powieliłem części","overlap",False)
send("Powiel czesc slupek szkicu 3D jako zly 50 cm w prawo","Nie powieliłem części","unsupported",False)
assert send("Cofnij zmiane szkicu 3D","Cofnąłem zmianę","undo")==c
assert send("Ponow zmiane szkicu 3D","Ponowiłem zmianę","redo")==d
(OUT/"recipe.json").write_text(json.dumps(d,indent=2))
tap(reveal("Zapisz szkic jako GLB"))
save=wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("enabled")=="true" and n.get("text","").upper() in ("SAVE","ZAPISZ")),None))
capture("glb-save-dialog");tap(save)
wait_for(lambda r:next((n for n in r.iter("node") if n.get("package","")=="pl.localagent.ai.bob" and "Zapisano i sprawdzono szkic GLB." in n.get("text","")),None))
capture("glb-saved")
paths=adb("shell","find","/sdcard/Download","/sdcard/Documents","-name","Bob-szkic.glb").decode().splitlines();assert len(paths)==1,paths
raw=adb("exec-out","cat",paths[0]);f=OUT/"model.glb";f.write_bytes(raw)
from verify_clone061 import check as verify
report=verify(f);(OUT/"report.json").write_text(json.dumps(report,indent=2))
print("PASS Android actual chat: cloned supported parts, overlap and unsupported placement held, undo/redo and verified SAF GLB export",flush=True)
