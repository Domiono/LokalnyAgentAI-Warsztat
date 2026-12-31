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
from research_conflicts_fixture066 import Q0,Q_ASCII,EXPECTED,COUNTS,URLS,QUERY,BODY
send(Q0,"Sprawdziłem publiczne strony","conflicts066-initial")
r=send(Q_ASCII,EXPECTED,"conflicts066-result")
assert r["anchor"]["sources"]==URLS and r["anchor"]["research_export"] is True and COUNTS in r["content"] and "UNVERIFIED" not in r["content"],r
# Actual system save picker, disposable emulator and synthetic report only.
# Scroll downward towards new report button (not the older large answer).
def at_bottom(text):
 for _ in range(10):
  root=ET.fromstring(dump());found=next((n for n in root.iter("node") if text in n.get("text","")),None)
  if found is not None:return found
  sv=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",sv.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-40),str(x),str(b+40),"450");time.sleep(1)
 capture("report-button-missing");raise RuntimeError("Report button missing")
tap(at_bottom("Zapisz raport źródeł (TXT)"))
namefield=lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("class")=="android.widget.EditText"),None)
filename=wait_for(namefield,timeout=30);name="Bob-konflikty066.txt" if filename.get("text","").endswith(".txt") else "Bob-konflikty066"
tap(filename);adb("shell","input","keycombination","113","29");adb("shell","input","text",name)
wait_for(lambda root:namefield(root) if namefield(root) is not None and namefield(root).get("text","")==name else None,timeout=15)
save=wait_for(lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("text","").upper() in ("SAVE","ZAPISZ") and n.get("enabled")=="true"),None),timeout=30)
capture("conflicts066-picker");tap(save)
wait_for(lambda root:next((n for n in root.iter("node") if n.get("package")=="pl.localagent.ai.bob" and n.get("text")=="Bob AI"),None),timeout=30)
# Only this known generated synthetic filename on disposable emulator; no private data.
paths=adb("shell","find /sdcard/Download /sdcard/Documents -name 'Bob-konflikty066*.txt' 2>/dev/null || true").decode().splitlines()
assert len(paths)==1,paths
raw=adb("exec-out","cat",paths[0]).decode("utf-8")
assert EXPECTED in raw and COUNTS in raw and BODY[1] in raw and "UNVERIFIED" not in raw
for i,u in enumerate(URLS,1):assert f"[S{i}] {u}" in raw and f"2026-03-0{i} (deklaracja strony)" in raw
(OUT/"conflicts066-report.txt").write_text(raw,encoding="utf-8")
log=adb("logcat","-d","-s","BobConflicts066QA:I").decode();assert log.count("search "+QUERY)==1,log
for url in URLS:assert log.count("read "+url)==1,log
print("PASS Android actual chat: offline conflict audit and actual saved TXT, no extra web requests",flush=True)
