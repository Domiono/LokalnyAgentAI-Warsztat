"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from errorloc_fixture060 import FILES
import struct
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,body in FILES.items():
 f=OUT/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(body.encode());adb("shell","mkdir","-p","/sdcard/Documents/BobQA/"+str(Path(name).parent));adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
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
r=send("Czy mozesz mi znalezc komunikat bledu Brak pliku w projekcie","Znalezione miejsca komunikatu w kodzie: 2","errorloc-found",False)
for x in ("1. a.py:3","2. b.py:5"):assert x in r["content"]
assert "c.py" not in r["content"] and "password" not in r["content"]
r=send("Pokaz drugi wynik z projektu","Wybrane miejsce 2, wiersz komunikatu 5","errorloc-preview",False);assert "5: status = 'Brak pliku'" in r["content"]
send("Pokaz kolejne wiersze","10: retry = 2","errorloc-next",False)
send("Znajdz komunikat bledu Brak pliku w projekcie","Znalezione miejsca komunikatu w kodzie: 2","errorloc-repeat",False)
f=OUT/"b-mutation.py";f.write_bytes(FILES["b.py"].encode()+b"new = 1\n");adb("push",str(f),"/sdcard/Documents/BobQA/b.py")
send("Pokaz miejsce 2","Plik zmienił się od wyszukiwania","errorloc-changed",False)
adb("push",str(OUT/"b.py"),"/sdcard/Documents/BobQA/b.py")
send("Znajdz komunikat bledu token w projekcie","Podaj zwykły fragment komunikatu","errorloc-held",False)
for name,body in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)==body.encode()
print("PASS Android actual chat: natural Polish error phrase, numbered location, next lines, stale and protected held, original files restored after deliberate QA mutation",flush=True)
