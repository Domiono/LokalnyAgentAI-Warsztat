"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,subprocess,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text):
 for newer,attempts in ((True,8),(False,4)):
  for _ in range(attempts):
   root=ET.fromstring(dump())
   found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","")),None)
   if found is not None:return found
   scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
   a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
   top=b+max(35,(d-b)//8);bottom=d-max(35,(d-b)//8)
   adb("shell","input","swipe",str(x),str(bottom if newer else top),str(x),str(top if newer else bottom),"450");time.sleep(1)
 (OUT/"reject069-unrevealed-history.json").write_text(json.dumps(history()[-4:],ensure_ascii=False,indent=2))
 capture("unrevealed");raise RuntimeError("Missing actual chat text")
def read_prefs(allow_missing=False):
 assert adb("get-serialno").startswith(b"emulator-")
 # exec-out can report the remote cat error as stdout even with status 0;
 # accept missing initial state ONLY after a separate run-as existence check.
 # A present but malformed/partly-written XML is never treated as empty.
 for attempt in range(12):
  result=subprocess.run(["adb","exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml"],capture_output=True,timeout=40)
  raw=result.stdout
  try:
   if result.returncode:raise ValueError("Remote preferences read failed")
   root=ET.fromstring(raw);assert root.tag=="map",root.tag
   return root
  except (ET.ParseError,ValueError):
   if allow_missing:
    exists=subprocess.run(["adb","shell","run-as","pl.localagent.ai.bob","test","-e","shared_prefs/private_agent.xml"],capture_output=True,timeout=40)
    if exists.returncode==1 and not exists.stdout.strip() and not exists.stderr.strip():return None
   print("Transient synthetic SharedPreferences read failure; rereading",flush=True)
   if attempt==11:
    (OUT/"reject069-invalid-prefs.xml").write_bytes(raw)
    raise
   time.sleep(.5)
 raise AssertionError("Unreachable preferences retry")
def history():
 root=read_prefs(allow_missing=True)
 if root is None:return []
 entry=root.find("string[@name='chat_history']")
 if entry is None:return []
 for attempt in range(8):
  try:
   rows=json.loads(entry.text or "")
   assert isinstance(rows,list) and all(isinstance(row,dict) for row in rows)
   return rows
  except json.JSONDecodeError:
   if attempt==7:raise
   time.sleep(.25);root=read_prefs();entry=root.find("string[@name='chat_history']")
   assert entry is not None
 raise AssertionError("Unreachable history retry")
from android_input065 import send_exact as send_text

def send(q,expected,label,submitted=None):
 before=history();send_text(q);deadline=time.monotonic()+60
 while time.monotonic()<deadline:
  rows=history()
  if len(rows)>=2 and rows!=before and rows[-2].get("role")=="user" and rows[-2].get("content")== (submitted or q) and rows[-1].get("role")=="assistant" and expected in rows[-1].get("content",""):break
  time.sleep(.5)
 else:
  (OUT/"reject069-unexpected-history.json").write_text(json.dumps(history()[-4:],ensure_ascii=False,indent=2));capture("reject069-unexpected-history");raise RuntimeError("Missing new exact saved reply")
 reveal(expected);last_turn(expected,submitted=submitted or q);capture(label);return history()[-1]
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from source_rejection_fixture069 import *
def log():
 return [x.split("BobReject069QA: ",1)[1] for x in adb("logcat","-d","-s","BobReject069QA:I","*:S").decode().splitlines() if "BobReject069QA: " in x]
def raw():
 root=read_prefs()
 return root.findtext("string[@name='source_rejection069']")
def sources(row,expected):
 a=row.get("anchor",{});assert a.get("sources")==expected and [x["url"] for x in a.get("read_sources",[])]==expected
 assert all("citation_indexes" in x and x["citation_indexes"] for x in a["read_sources"])
initial=send(SEARCH,"Sprawdziłem publiczne strony","reject069-start");sources(initial,URLS)
seen=log();assert seen==["search "+Q,"read "+URLS[0],"read "+URLS[1]];send(REJECT,"Zapamiętałem odrzucenie","reject069-save");assert log()==seen
# Android JSONObject may JSON-escape "/" in URLs. Validate decoded semantics
# and the complete row, not a raw URL substring or a weaker success message.
saved=raw()
try:
 import source_rejection069 as exclusion
 from agent import digest
 key=exclusion.topic(Q)
 identity=digest(key+"\n"+URLS[0])
 records=exclusion.load(saved)
 assert set(records)=={identity}
 row=records[identity]
 evidence=initial["anchor"]["read_sources"][0]
 import research_audit059 as audit
 assert row==[key,URLS[0],evidence["read_at_epoch_ms"],row[3],digest(audit.quoted(evidence)[0])]
 assert row[3]>=row[2]
 # Privacy is checked after unescaping as well as over the stored serialization.
 decoded=json.dumps(records,ensure_ascii=False)
 for encoded in (saved,decoded):
  assert Q not in encoded and "obsluguje format" not in encoded
except (AssertionError,TypeError,ValueError,KeyError):
 # Only synthetic QA data; retain the exact raw record if the retry fails.
 (OUT/"reject069-invalid-record.txt").write_text(str(saved),encoding="utf-8")
 raise
sources(send(REPEAT,"Powtórne publiczne wyszukiwanie z Twoim wyłączeniem","reject069-repeat"),[URLS[1]])
assert log()[len(seen):]==["search "+Q,"read "+URLS[1]]
adb("shell","am","force-stop","pl.localagent.ai.bob")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
seen=log();send(OTHER_REPEAT,"Nie mam aktywnych odrzuconych","reject069-other");assert log()==seen
sources(send(EXPLICIT,"Powtórne publiczne wyszukiwanie z Twoim wyłączeniem","reject069-explicit"),[URLS[1]]);assert log()[len(seen):]==["search "+Q,"read "+URLS[1]]
send(CLEAR,"Usunąłem odrzucenia","reject069-clear");assert json.loads(raw())=={}
seen=log();send(EXPLICIT,"Nie mam aktywnych odrzuconych","reject069-missing");assert log()==seen
sources(send(SEARCH,"Sprawdziłem publiczne strony","reject069-normal"),URLS)
assert log()[len(seen):]==["search "+Q,"read "+URLS[0],"read "+URLS[1]]
print("PASS Android public source rejection saved exact question, fresh exclusion, other topic holds, clear",flush=True)
