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
from research_recovery_body_fixture069 import *
r=send(Q,RESTRICTED,"recoverybody069-research")
assert r["anchor"]["sources"]==URLS and r["anchor"]["source_synthesis068"]["state"]=="single",r
saved=r["anchor"]["read_sources"]
assert EXTRA in saved[0]["excerpts"] and saved[0]["excerpts"].index(EXTRA) in saved[0]["body_indexes"] and saved[0]["excerpts"].index(EXTRA) not in saved[0]["citation_indexes"],saved[0]
assert [[v["url"] for v in x["external_refs068"]] for x in saved]==[[REFS[0]],[REFS[1]]],saved
log=adb("logcat","-d","-s","BobRecoveryBody069QA:I").decode();assert log.count("search ")==1 and log.count("specialized ")==1 and log.count("read ")==3,log
r=send(FOLLOW,EXPECTED,"recoverybody069-alternatives")
assert r["anchor"]["sources"]==URLS+REFS and r["anchor"]["read_sources"][:2]==saved and DISTINCT in r["content"] and "Deklarowane wspólne pochodzenie z [S1], [S2]" in r["content"] and TRAP not in r["content"],r
send(FOLLOW,"Nie znalazłem pasujących, bezpiecznych odnośników","recoverybody069-no-more")
log=adb("logcat","-d","-s","BobRecoveryBody069QA:I").decode()
assert log.count("search ")==1 and [line.split("read ",1)[1] for line in log.splitlines() if "read " in line]==READS and log.count("specialized ")==1,log
print("PASS Android actual chat: irrelevant general body→restricted fallback two same-publisher pages, explicit observed references only, duplicate/publisher signals and separate-domain actual body without independent claim",flush=True)
