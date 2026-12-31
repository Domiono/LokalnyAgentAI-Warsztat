"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from java_import_group_fixture069 import FILES,GOAL,READ,EXPECTED,TARGET
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,body in FILES.items():
 f=OUT/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(body);adb("shell","mkdir","-p","/sdcard/Documents/BobQA/"+str(Path(name).parent));adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text,latest=False):
 for _ in range(10):
  root=ET.fromstring(dump())
  found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-30 if latest else b+30),str(x),str(b+30 if latest else d-30),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing actual chat text")
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 # SharedPreferences can be read while its XML is being rewritten. Retry
 # only transient parse failures; never treat an empty/corrupt read as history.
 for attempt in range(8):
  raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
  try:
   root=ET.fromstring(raw)
   assert root.tag=="map",root.tag
   entry=root.find("string[@name='chat_history']")
   rows=json.loads(entry.text or "") if entry is not None else []
  except (ET.ParseError,json.JSONDecodeError):
   if attempt==7:raise
   print("Transient synthetic SharedPreferences parse failure; rereading",flush=True)
   time.sleep(.25);continue
  assert isinstance(rows,list) and all(isinstance(row,dict) for row in rows)
  return rows
 raise AssertionError("Unreachable history retry")
from android_input065 import send_exact as send_text

def send(q,expected,label,preview=False):
 import unicodedata
 typed="".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
 assert typed.isascii()
 # Both answers begin with the same graph diagnosis; never use an earlier
 # visible read-only bubble as proof of the later repair proposal. The actual
 # graph may need repeated SAF reads, so wait for the fresh persisted pair.
 before=len(history());send_text(typed)  # send_exact verifies the actual input before submit
 latest=None
 until=time.monotonic()+120
 while time.monotonic()<until:
  rows=history()
  if len(rows)>=before+2 and rows[-2].get("role")=="user" and rows[-1].get("role")=="assistant":
   latest=rows[-2:]
   assert latest[0].get("content")==typed,latest
   assert expected in latest[1].get("content",""),latest
   break
  time.sleep(1)
 else:
  capture(label+"-no-fresh-pair")
  (OUT/(label+"-history.json")).write_text(json.dumps(history(),ensure_ascii=False),encoding="utf-8")
  raise AssertionError("No fresh exact submitted pair after 120 seconds")
 (OUT/(label+"-latest-pair.json")).write_text(json.dumps(latest,ensure_ascii=False),encoding="utf-8")
 # Fresh response must also be visible in actual UI, not only in saved state.
 reveal(expected,latest=True);last_turn(expected,submitted=typed);capture(label);return latest[1]
for attempt in range(4):
 root=ET.fromstring(dump())
 if any("documentsui" in n.get("package","") for n in root.iter("node")):break
 tap(node("Projekt:"));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None)))
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)))
node("Projekt: BobQA")
read=send(READ,"Nie zapisałem plików","javagraph069-readonly",False)
assert "W 2 plikach Java" in read["content"] and "Graf lokalnych importów po zmianie jest spójny" in read["content"]
send(GOAL,"Przygotowałem jedną grupę zmian do zatwierdzenia","javagraph069-proposal",False)
assert "W 2 plikach Java" in history()[-1]["content"] and "jedną grupę zmian do zatwierdzenia" in history()[-1]["content"]
for k,v in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+k)==v
def approval(expected,label):
 turns=len(history())
 tap(reveal("Zapisz poprawkę"))
 modal=wait_for(lambda root:next((v for v in root.iter("node") if v.get("resource-id")=="android:id/button1" and v.get("text","").lower()=="zapisz grupę"),None));tap(modal)
 for _ in range(90):
  rows=history()
  if len(rows)>turns and rows[-1].get("role")=="assistant":
   assert expected in rows[-1]["content"],rows[-1];break
  time.sleep(1)
 else:raise AssertionError("Group approval did not append fresh response")
 reveal(expected);capture(label)
changed=OUT/"target-changed.java";changed.write_bytes(FILES[TARGET]+b"// changed\n");adb("push",str(changed),"/sdcard/Documents/BobQA/"+TARGET)
approval("zakres projektu zmieniły","javagraph069-stale")
for k in EXPECTED:assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+k)==FILES[k]
adb("push",str(OUT/TARGET),"/sdcard/Documents/BobQA/"+TARGET)
approval("Po zapisie potwierdziłem wszystkie pliki i graf importów","javagraph069-saved")
for k,v in {**FILES,**EXPECTED}.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+k)==v
print("PASS Android UI: natural goal, local Java graph, actual stale held, exact approved pair and post-write verification",flush=True)
