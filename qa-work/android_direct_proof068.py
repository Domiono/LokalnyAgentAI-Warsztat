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
from direct_proof_fixture068 import *
r=send(Q,INCOMPLETE,"directproof068-missing");assert r["anchor"]["sources"]==[URLS[1]] and [x["state"] for x in r["anchor"]["direct_slots068"]]==["failed","full"],r
saved=r["anchor"]["read_sources"][0]
send("Szukaj dalej","Podaj dwa nowe adresy","directproof068-broad-held")
r=send(RETRY,SHARED,"directproof068-retried");assert r["anchor"]["sources"]==[URLS[1],URLS[0]] and r["anchor"]["read_sources"][0]==saved and r["anchor"]["source_synthesis068"]["state"]=="shared",r
send(RETRY,"Nie ma jednego brakującego odczytu","directproof068-no-extra")
r=send(Q2,INCOMPLETE,"directproof068-partial");assert [x["state"] for x in r["anchor"]["direct_slots068"]]==["full","partial"] and "9 kg:" not in r["content"],r
r=send(Q3,"Nie liczę go jako drugiego źródła","directproof068-alias");assert [x["state"] for x in r["anchor"]["direct_slots068"]]==["full","duplicate"] and r["anchor"]["sources"]==URLS[5:],r
log=adb("logcat","-d","-s","BobDirectProof068QA:I").decode()
assert log.count("search ")==0 and [line.split("read ",1)[1] for line in log.splitlines() if "read " in line]==URLS[:2]+URLS[:1]+URLS[2:5],log
print("PASS Android actual chat: missing direct slot, single retry, shared text, partial and duplicate redirect without extra GET",flush=True)
