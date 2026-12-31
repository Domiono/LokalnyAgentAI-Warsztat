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
from research_synthesis_fixture068 import Q,EXPLICIT,CONFLICT,NUMERIC,CURRENT_ASCII,CURRENT_NOTE,UNKNOWN,URLS,CURRENT_URLS,UNKNOWN_URL,INTRO
r=send(Q,CONFLICT,"synthesis068-conflict")
assert r["anchor"]["source_synthesis068"]["state"]=="conflicting" and r["anchor"]["goal_public068"]["last_step"]["status"]=="inconclusive" and r["anchor"]["sources"]==URLS and NUMERIC[0] in r["content"] and NUMERIC[1] in r["content"] and "99 kg" not in r["content"],r
for row,intro in zip(r["anchor"]["read_sources"],INTRO):assert row["excerpts"][row["citation_indexes"][0]]==intro,r
r=send(Q,"Korzystam lokalnie z poprzedniego potwierdzonego odczytu","synthesis068-cached")
assert r["anchor"]["source_synthesis068"]["time"]=="cached_not_current" and CONFLICT in r["content"],r
log=adb("logcat","-d","-s","BobSynthesis068QA:I").decode()
assert log.count("search ")==1 and log.count("read ")==2,log
r=send(EXPLICIT,CONFLICT,"synthesis068-explicit")
assert r["anchor"]["goal_public068"]["network"]=="public_read",r
for n in range(2):
 r=send(CURRENT_ASCII,CURRENT_NOTE,"synthesis068-current"+str(n))
 assert r["anchor"]["source_synthesis068"]["time"]=="current_unconfirmed" and r["anchor"]["goal_public068"]["last_step"]["status"]=="inconclusive" and r["anchor"]["goal_public068"]["network"]=="public_read" and "2025-01-02" in r["content"],r
r=send(UNKNOWN,"Nie odnalazłem pełnego dopasowania w odczytanych cytatach.","synthesis068-unknown")
assert r["anchor"]["source_synthesis068"]["state"]=="unknown" and r["anchor"]["goal_public068"]["last_step"]["status"]=="inconclusive",r
log=adb("logcat","-d","-s","BobSynthesis068QA:I").decode()
assert log.count("search ")==5 and log.count("read ")==9,log
for url in URLS+CURRENT_URLS:assert log.count("read "+url)==2,log
assert log.count("read "+UNKNOWN_URL)==1,log
print("PASS Android actual chat: full-body conflict evidence, local repeat, explicit+current fresh, unknown without body.",flush=True)
