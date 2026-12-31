"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from local_app_preview_fixture064 import Q,FORM,ASK,MODIFIED
FILES={}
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
send(ASK,"Nie potwierdziłem programu","apppreview064-empty",False)
send(Q,"Utworzyłem działający lokalnie kalkulator","apppreview064-created",False)
raw=adb("exec-out","cat","/sdcard/Documents/BobQA/proba.html")
send_text(ASK)
node("Podgląd programu (offline)");capture("apppreview064-opened")
def webfields(r):
 web=next((x for x in r.iter("node") if x.get("class")=="android.webkit.WebView"),None)
 if web is None:return None
 fields=[n for n in web.iter("node") if n.get("class")=="android.widget.EditText" and n.get("enabled")=="true"]
 return fields if fields else None
def fill_web(i,value):
 field=wait_for(lambda r:webfields(r)[i] if webfields(r) and len(webfields(r))>i else None)
 tap(field);time.sleep(.5);adb("shell","input","text",value);time.sleep(.6)
 # This emulator often has a hardware keyboard: Back closes the entire dialog
 # when no IME is visible. Only dismiss a positively observed input method.
 ime=adb("shell","dumpsys","input_method").decode("utf-8","replace")
 if re.search(r"\bmInputShown=true\b",ime):
  adb("shell","input","keyevent","4");time.sleep(.6)
 node("Podgląd programu (offline)")
fill_web(0,"100");fill_web(1,"3")
tap(node("Oblicz"));wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","")=="300" or n.get("content-desc","")=="300"),None));capture("apppreview064-calculator")
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").casefold()=="zamknij"),None)));time.sleep(1)
assert adb("exec-out","cat","/sdcard/Documents/BobQA/proba.html")==raw
p=OUT/"modified.html";p.write_bytes(MODIFIED);adb("push",str(p),"/sdcard/Documents/BobQA/proba.html")
send(ASK,"Nie potwierdziłem programu","apppreview064-tamper",False)
send(FORM,"Utworzyłem lokalny formularz HTML","apppreview064-form-created",False)
form=adb("exec-out","cat","/sdcard/Documents/BobQA/proba-form.html")
tap(reveal("Otwórz podgląd programu"));node("Podgląd programu (offline)")
fill_web(0,"Test");tap(node("Dodaj wpis"));node("Liczba wpisów: 1");capture("apppreview064-form")
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").casefold()=="zamknij"),None)));time.sleep(1)
assert adb("exec-out","cat","/sdcard/Documents/BobQA/proba-form.html")==form
print("PASS Android UI: actual isolated in-chat calculator and form, tamper held, source unchanged",flush=True)
