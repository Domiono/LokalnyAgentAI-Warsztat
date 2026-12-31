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
from research_report_fixture068 import *
r=send(Q,"Sprawdziłem publiczne strony","report068-initial");assert r["anchor"]["sources"]==URLS,r
saved=r["anchor"]["read_sources"]
r=send(REPORT,"Przygotowałem lokalny raport","report068-evidence");assert r["anchor"]["read_sources"]==saved and r["anchor"]["research_export_mode068"]=="evidence" and r["anchor"]["research_export"] is True,r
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
filename=wait_for(namefield,timeout=30);name="Bob-evidence068.txt" if filename.get("text","").endswith(".txt") else "Bob-evidence068"
tap(filename);adb("shell","input","keycombination","113","29");adb("shell","input","text",name)
wait_for(lambda root:namefield(root) if namefield(root) is not None and namefield(root).get("text","")==name else None,timeout=15)
save=wait_for(lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("text","").upper() in ("SAVE","ZAPISZ") and n.get("enabled")=="true"),None),timeout=30)
capture("report068-picker");tap(save)
wait_for(lambda root:next((n for n in root.iter("node") if n.get("package")=="pl.localagent.ai.bob" and n.get("text")=="Bob AI"),None),timeout=30)
# Only this known generated synthetic filename on disposable emulator; no private data.
paths=adb("shell","find /sdcard/Download /sdcard/Documents -name 'Bob-evidence068*.txt' 2>/dev/null || true").decode().splitlines()
assert len(paths)==1,paths
raw=adb("exec-out","cat",paths[0]).decode("utf-8")
assert LABEL in raw and "Pominięto cytat mogący zawierać dane wrażliwe" in raw and "test@example.org" not in raw and "UNVERIFIED" not in raw and "99 kg" not in raw,raw
for i,u in enumerate(URLS,1):assert f"[S{i}] {u}" in raw and DATES[i-1]+" (deklaracja strony)" in raw,raw
for v in INTRO+NUM:assert v in raw,raw
assert "UTC" in raw and "nie dowodzą prawdziwości" in raw
(OUT/"report068-evidence.txt").write_text(raw,encoding="utf-8")
# SAF save is asynchronous; wait for its own actual persisted confirmation and
# same-source anchor before sending another prompt, not the old visible report.
reveal("Raport TXT zapisany i potwierdzony.")
for _ in range(20):
 h=history()
 if h[-1].get("role")=="assistant" and h[-1].get("content")=="Raport TXT zapisany i potwierdzony.":break
 time.sleep(.5)
else: capture("report068-save-confirmation-missing");raise AssertionError("Missing persisted SAF confirmation")
assert h[-1]["anchor"]["read_sources"]==saved and h[-1]["anchor"]["sources"]==URLS,h[-1]
assert "research_export" not in h[-1]["anchor"] and "research_export_mode068" not in h[-1]["anchor"],h[-1]
capture("report068-save-confirmed")
try:
 r=send(LIST,"Przygotowałem lokalny raport","report068-list")
 assert r["anchor"]["research_export_mode068"]=="list" and r["anchor"]["read_sources"]==saved,r
except Exception:
 capture("report068-list-failure")
 (OUT/"report068-list-history.json").write_text(json.dumps(history()[-4:],ensure_ascii=False),encoding="utf-8")
 raise
# Locate the exact LIST user bubble first, then scroll only toward newer rows.
# The assistant's bubble contains several source buttons before its export button;
# a matching old evidence export button above LIST must never be selected.
reveal(LIST)
def list_button():
 seen_list=False
 for _ in range(12):
  root=ET.fromstring(dump())
  rows=list(root.iter("node"))
  for n in rows:
   if n.get("package")!="pl.localagent.ai.bob":continue
   if n.get("text")==LIST:seen_list=True
   if seen_list and n.get("class")=="android.widget.Button" and n.get("text")=="Zapisz raport źródeł (TXT)":
    # The visible button follows LIST, and persisted LIST is still latest.
    h=history()
    assert h[-2].get("content")==LIST and h[-1].get("anchor",{}).get("research_export_mode068")=="list",h[-2:]
    return n
  assert seen_list,"LIST user bubble not observed before advancing"
  sv=next(n for n in rows if n.get("class")=="android.widget.ScrollView" and n.get("package")=="pl.localagent.ai.bob")
  a,b,c,d=map(int,re.findall(r"\d+",sv.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-40),str(x),str(b+40),"450");time.sleep(1)
 capture("report068-list-button-missing");raise RuntimeError("New LIST export button not revealed")
tap(list_button())
filename=wait_for(namefield,timeout=30);name="Bob-list068.txt" if filename.get("text","").endswith(".txt") else "Bob-list068"
tap(filename);adb("shell","input","keycombination","113","29");adb("shell","input","text",name)
wait_for(lambda root:namefield(root) if namefield(root) is not None and namefield(root).get("text","")==name else None,timeout=15)
tap(wait_for(lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("text","").upper() in ("SAVE","ZAPISZ") and n.get("enabled")=="true"),None),timeout=30))
wait_for(lambda root:next((n for n in root.iter("node") if n.get("package")=="pl.localagent.ai.bob" and n.get("text")=="Bob AI"),None),timeout=30)
reveal("Raport TXT zapisany i potwierdzony.")
paths=adb("shell","find /sdcard/Download /sdcard/Documents -name 'Bob-list068*.txt' 2>/dev/null || true").decode().splitlines()
assert len(paths)==1,paths
raw=adb("exec-out","cat",paths[0]).decode("utf-8")
assert "Liczba potwierdzonych odczytów:" in raw and all(u in raw for u in URLS),raw
assert not any(v in raw for v in INTRO+NUM+[LABEL,PRIVATE,"UNVERIFIED","99 kg"]),raw
(OUT/"report068-list.txt").write_text(raw,encoding="utf-8")
capture("report068-list-saved")
# Wait for the second save's new persisted confirmation (not a previous bubble).
for _ in range(20):
 h=history()
 if h[-1].get("role")=="assistant" and h[-1].get("content")=="Raport TXT zapisany i potwierdzony." and h[-2].get("anchor",{}).get("research_export_mode068")=="list":break
 time.sleep(.5)
else: raise AssertionError("Missing new list SAF confirmation")
# An older report can still be saved, but must never become the current source
# context after a different conversation turn.
send("Jak masz na imie?","Mam na imię","report068-new-context")
before=history();assert "anchor" not in before[-1],before[-1]
tap(reveal("Zapisz raport źródeł (TXT)"))
filename=wait_for(namefield,timeout=30);name="Bob-stale068.txt" if filename.get("text","").endswith(".txt") else "Bob-stale068"
tap(filename);adb("shell","input","keycombination","113","29");adb("shell","input","text",name)
wait_for(lambda root:namefield(root) if namefield(root) is not None and namefield(root).get("text","")==name else None,timeout=15)
tap(wait_for(lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("text","").upper() in ("SAVE","ZAPISZ") and n.get("enabled")=="true"),None),timeout=30))
wait_for(lambda root:next((n for n in root.iter("node") if n.get("package")=="pl.localagent.ai.bob" and n.get("text")=="Bob AI"),None),timeout=30)
for _ in range(20):
 h=history()
 if h[-1].get("role")=="assistant" and h[-1].get("content")=="Raport TXT zapisany i potwierdzony." and h[-2]==before[-1]:break
 time.sleep(.5)
else: raise AssertionError("Missing stale older report's new SAF confirmation")
assert "anchor" not in h[-1],h[-1]
paths=adb("shell","find /sdcard/Download /sdcard/Documents -name 'Bob-stale068*.txt' 2>/dev/null || true").decode().splitlines();assert len(paths)==1,paths
raw=adb("exec-out","cat",paths[0]).decode("utf-8");assert all(u in raw for u in URLS),raw
(OUT/"report068-stale.txt").write_text(raw,encoding="utf-8")
capture("report068-stale-saved")
log=adb("logcat","-d","-s","BobReport068QA:I").decode();assert log.count("search "+QUERY)==1,log
for url in URLS:assert log.count("read "+url)==1,log
print("PASS Android actual chat: local TXT actual citations, dates, source IDs, sensitive quote omitted; no extra GET",flush=True)
