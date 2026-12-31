"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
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
def send(q,expected,label):
 send_text(q);reveal(expected);last_turn(expected,submitted=q);capture(label);return history()[-1]
r=send("Porownaj w internecie Silnik Alfa i Silnik Beta pod katem licencji","Oba tematy mają odczytane fragmenty","researchpair062-both")
assert "Silnik Alfa license MIT" in r["content"] and "Silnik Beta license Apache" in r["content"] and "Silnik Delta license" not in r["content"],r
assert r["anchor"]["sources"]==["https://example.org/a","https://example.org/b"] and r["anchor"]["research_pair062"] is True,r
r=send("A ile to kosztuje?","Porównanie niepełne","pairfollow062-price")
assert "Silnik Alfa price is 150" in r["content"] and r["anchor"]["research_pair_topics062"]==["Silnik Alfa","Silnik Beta"],r
r=send("A pod katem wymagan sprzetowych?","Oba tematy mają odczytane fragmenty","pairfollow062-ram")
assert "Silnik Alfa system requirements include 4 GB" in r["content"] and "Silnik Beta system requirements include 6 GB" in r["content"],r
assert r["anchor"]["sources"]==["https://example.org/e","https://example.org/f"] and r["anchor"]["research_pair_topics062"]==["Silnik Alfa","Silnik Beta"],r
r=send("A co z moim kontem?","Nie zgaduję","pairfollow062-private")
assert r["anchor"]["sources"]==["https://example.org/e","https://example.org/f"],r
print("PASS Android actual chat: both original topics retained through independent follow-ups and partial result, verified new links, private context held",flush=True)
