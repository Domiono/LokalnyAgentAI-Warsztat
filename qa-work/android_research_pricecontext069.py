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
from research_pricecontext_fixture069 import *
r=send(Q,"Mam dwa pasujące odczyty z różnych domen","pricecontext069-initial");a=r["anchor"];assert a["sources"]==URLS[:2],r
saved=a["read_sources"]
assert saved[0]["excerpts"]==[FIRST] and saved[1]["excerpts"]==[SECOND,ALT],saved
assert "Nie potwierdziłem jednej porównywalnej stawki miesięcznej" in r["content"] and all(v in r["content"] for v in [FIRST,SECOND,ALT]) and "UNVERIFIED" not in r["content"],r
r=send(ASK,HELD,"pricecontext069-held");assert "suma wyniesie" not in r["content"] and r["anchor"]["read_sources"]==saved,r
r=send(Q2,"Mam dwa pasujące odczyty z różnych domen","pricecontext069-good");a=r["anchor"];assert a["sources"]==URLS[2:],r
saved=a["read_sources"]
r=send(ASK,"suma wyniesie 149.88 PLN","pricecontext069-total");assert r["anchor"]["read_sources"]==saved,r
log=adb("logcat","-d","-s","BobPriceContext069QA:I").decode()
assert [line.split("search ",1)[1] for line in log.splitlines() if "search " in line]==QUERIES and [line.split("read ",1)[1] for line in log.splitlines() if "read " in line]==URLS,log
print("PASS Android actual chat: full pricing terms and alternative plan hold, safe identical price calculation",flush=True)
