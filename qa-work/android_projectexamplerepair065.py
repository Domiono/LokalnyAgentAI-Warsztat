"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from project_example_repair_fixture065 import FILES,Q,EXPECTED,SAVE1,SAVE2,REPAIRED
from negative_lesson_fixture065 import FAIL_CSV,PASS_CSV,REJECT
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,body in FILES.items():
 f=OUT/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(body);adb("shell","mkdir","-p","/sdcard/Documents/BobQA/"+str(Path(name).parent));adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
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
from android_input065 import send_exact as send_text

def send(q,expected,label,preview=True):
 send_text(q);reveal(expected);last_turn(expected,submitted=q);capture(label)
 row=history()[-1]
 if preview:
  assert row.get("anchor",{}).get("kind")=="local_blender",row
  image=row.get("image","");assert re.fullmatch(r"[a-zA-Z0-9._-]+",image),row
  png=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+image)
  assert png.startswith(b"\x89PNG\r\n\x1a\n") and len(png)>1000
  (OUT/(label+"-preview.png")).write_bytes(png)
  return row["anchor"]["recipe"]
 return row
for attempt in range(4):
 root=ET.fromstring(dump())
 if any("documentsui" in n.get("package","") for n in root.iter("node")):break
 tap(node("Projekt:"));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None)))
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)))
node("Projekt: BobQA")
send(Q,"Brak zapisanych testów","projectexamplerepair065-empty",False)
for q in (SAVE1,SAVE2):send(q,"Zapamiętałem testy dla","projectexamplerepair065-memory-"+str(q==SAVE2),False)
def saved():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return ET.fromstring(raw).find("string[@name='saved_math_cases059']").text
memory=saved()
def csvdata(data):
 f=OUT/"Tests.csv";f.write_bytes(data);adb("push",str(f),"/sdcard/Documents/BobQA/Tests.csv")
csvdata(FAIL_CSV)
send("Dopasuj wzor w Cost.py do zapisanych testow","po zmianie 3/3","projectexamplerepair065-single",False)
send(REJECT,"regresje 2","projectexamplerepair065-rejected",False)
send(Q,"Nie powtarzam propozycji","projectexamplerepair065-negative-held",False)
adb("shell","rm","/sdcard/Documents/BobQA/Tests.csv")
send(Q,"nie mogę odczytać tego samego pliku dowodowego","projectexamplerepair065-negative-unavailable",False)
csvdata(PASS_CSV)
send(Q,EXPECTED,"projectexamplerepair065-proposal",False)
for k,v in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+k)==v
assert saved()==memory
def approve():
 tap(reveal("Zapisz poprawkę"))
 modal=wait_for(lambda root:next((v for v in root.iter("node") if v.get("resource-id")=="android:id/button1" and v.get("text","").lower()=="zapisz grupę"),None));tap(modal)
csvdata(FAIL_CSV)
turns=len(history());approve()
for _ in range(90):
 rows=history()
 if len(rows)>turns and "Nie powtarzam propozycji" in rows[-1].get("content",""):break
 time.sleep(1)
else:raise AssertionError("Group approval did not deliver a fresh negative lesson hold")
capture("projectexamplerepair065-negative-approval-held")
for k,v in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+k)==v
csvdata(PASS_CSV)
f=OUT/"Cost-changed.py";f.write_bytes(FILES["Cost.py"]+b"# changed\n");adb("push",str(f),"/sdcard/Documents/BobQA/Cost.py")
approve();reveal("Projekt, pliki lub zapisane testy zmieniły się");capture("projectexamplerepair065-stale")
assert adb("exec-out","cat","/sdcard/Documents/BobQA/Average.py")==FILES["Average.py"] and saved()==memory
adb("push",str(OUT/"Cost.py"),"/sdcard/Documents/BobQA/Cost.py")
time.sleep(2);approve();reveal("Zapisano sprawdzoną grupę");capture("projectexamplerepair065-saved")
for k,v in REPAIRED.items():
 actual=adb("exec-out","cat","/sdcard/Documents/BobQA/"+k);assert actual==v;(OUT/("projectexamplerepair065-verified-"+k)).write_bytes(actual)
assert saved()==memory
print("PASS Android UI: actual autonomous search over saved tests, coordinated 2-file repair, stale held, approved exact bytes",flush=True)
