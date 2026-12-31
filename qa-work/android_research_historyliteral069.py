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
 for i in range(20):
  root=ET.fromstring(dump())
  found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  y1,y2=(b+30,d-30) if i<10 else (d-30,b+30)
  adb("shell","input","swipe",str(x),str(y1),str(x),str(y2),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing actual chat text")
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
from android_input065 import send_exact as send_text

def send(q,expected,label):
 send_text(q);reveal(expected);last_turn(expected,submitted=q);capture(label);return history()[-1]
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from research_historyliteral_fixture069 import *
r=send("Otworz "+URLS[0],"Odczytałem publiczną stronę","historyliteral069-first");a=r["anchor"];assert a["url"]==URLS[0] and a["page_body_indexes069"],r
r=send(Q,HOLD,"historyliteral069-cold");assert all(v not in r["content"] for v in [METADATA,REVERSE,SPLIT,"UNVERIFIED"]),r
tap(node("Przeglądarka Boba"))
field=lambda root:next((n for n in root.iter("node") if n.get("class")=="android.widget.EditText"),None)
for attempt in range(3):
 e=wait_for(field);tap(e);time.sleep(.4);adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67")
 for piece in range(0,len(URLS[1]),12):adb("shell","input","text",shlex.quote(URLS[1][piece:piece+12]));time.sleep(.3)
 try:wait_for(lambda root:field(root) if field(root) is not None and field(root).get("text","")==URLS[1] else None,timeout=8);break
 except Exception:pass
else:raise RuntimeError("Cannot enter exact browser URL")
tap(node("Otwórz"));node("Odczyt gotowy");tap(node("Do rozmowy"));reveal(GOOD);last_turn(GOOD,submitted="Przenieś do rozmowy odczyt: "+URLS[1]);r=history()[-1];assert r["anchor"]["page_body_indexes069"] and r["anchor"]["url"]==URLS[1],r
capture("historyliteral069-shared")
for q,want,label in [(Q,SUCCESS,"exact"),(BAD,MALFORMED,"malformed"),(H,SUCCESS,"history"),(MISSING,HOLD,"missing")]:
 r=send(q,want,"historyliteral069-"+label)
 if label!="second":assert all(v not in r["content"] for v in [METADATA,REVERSE,SPLIT,"UNVERIFIED"]),r
 if label in ("exact","history"):assert GOOD in r["content"],r
 if label=="history":assert r["anchor"]["sources"]==[URLS[1]],r
 if label=="missing":assert r["anchor"]["sources"]==[],r
log=adb("logcat","-d","-s","BobHistoryLiteral069QA:I").decode()
assert [line.split("search ",1)[1] for line in log.splitlines() if "search " in line]==[] and [line.split("read ",1)[1] for line in log.splitlines() if "read " in line]==URLS,log
print("PASS Android actual chat: exact saved body phrase lookup across two pages and negative guards",flush=True)
