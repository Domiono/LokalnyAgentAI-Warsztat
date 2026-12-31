"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from android_activity_fixture069 import FILES,GOAL as TASK,READ,EXPECTED,TARGET,OTHER,PACKAGE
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
read=send(READ,"Nie zapisałem pliku","androidactivity069-readonly",False)
assert "istniejący ekran" in read["content"]
row=send(TASK,"Zatwierdź zapis","androidactivity069-proposal",False)
assert "istniejący ekran" in row["content"] and "exported=false" in row["content"] and "nie uruchomiłem projektu" in row["content"]
for k,v in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+k)==v
def approval_result(before,expected,label):
 # Approval must append a fresh assistant turn. History inspection is strictly
 # confined to our disposable emulator; never accept an earlier matching bubble.
 for _ in range(90):
  rows=history()
  if len(rows)>before:
   row=rows[-1]
   if row.get("role")=="assistant":
    assert expected in row.get("content",""),f"Unexpected actual approval reply: {row.get('content')}"
    break
  time.sleep(1)
 else:raise AssertionError("Approval did not append a response")
 for _ in range(12):
  tree=ET.fromstring(dump())
  if any(expected in n.get("text","") for n in tree.iter("node")):
   capture(label);return
  scroll=next(n for n in tree.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-30),str(x),str(b+30),"450");time.sleep(1)
 capture(label+"-not-visible");raise AssertionError("Verified latest approval reply not visible in chat")
def approve():
 tap(reveal("Zapisz poprawkę"))
 modal=wait_for(lambda root:next((v for v in root.iter("node") if v.get("resource-id")=="android:id/button1" and v.get("text","").lower()=="zapisz"),None));tap(modal)
changed=OUT/"changed.java";changed.write_bytes(FILES["src/pl/bob/qaactivity/DetailsActivity.java"]+b"\n")
adb("push",str(changed),"/sdcard/Documents/BobQA/src/pl/bob/qaactivity/DetailsActivity.java")
turns=len(history());approve();approval_result(turns,"Manifest, kod ekranów lub zakres projektu Android zmienił","androidactivity069-stale")
assert adb("exec-out","cat","/sdcard/Documents/BobQA/AndroidManifest.xml")==FILES["AndroidManifest.xml"]
adb("push",str(OUT/"src/pl/bob/qaactivity/DetailsActivity.java"),"/sdcard/Documents/BobQA/src/pl/bob/qaactivity/DetailsActivity.java")
time.sleep(2);turns=len(history());approve();approval_result(turns,"Zapisano AndroidManifest.xml","androidactivity069-saved")
for k,v in {**FILES,TARGET:EXPECTED}.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+k)==v
print("PASS Android UI: natural Android internal Activity declaration, exact local graph, stale held, exact reviewed repair",flush=True)

# Build only frozen synthetic QA sources, not arbitrary Bob workspace code.
# The complete Bob UI approval above must have produced the exact manifest used.
from android_activity_build_fixture069 import build_pair
assert adb("get-serialno").startswith(b"emulator-")
assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+TARGET)==EXPECTED
apps=OUT/"activity-apks";proof=build_pair(apps)
def exact(text):
 return wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==PACKAGE and n.get("text")==text),None),timeout=45)
if ("package:"+PACKAGE) in adb("shell","pm","list","packages",PACKAGE).decode("utf-8","replace").splitlines():adb("uninstall",PACKAGE)
try:
 for label,marker in [("before","ACTIVITY_NOT_FOUND"),("after","DETAIL_SCREEN_OK")]:
  apk=apps/(label+".apk")
  assert "Success" in adb("install","-r",str(apk),timeout=120).decode("utf-8","replace")
  adb("shell","am","force-stop",PACKAGE)
  started=adb("shell","am","start","-W","-n",PACKAGE+"/.MainActivity").decode("utf-8","replace")
  assert "Status: ok" in started,started
  tap(exact("OPEN DETAILS"))
  exact(marker)
  capture("androidactivity069-runtime-"+label)
  print("PASS actual synthetic Android",label,marker,flush=True)
finally:
 adb("shell","am","force-stop",PACKAGE)
 adb("uninstall",PACKAGE)
print("PASS Android real trusted synthetic APK transition before ActivityNotFoundException, after Detail screen, same compiled code",flush=True)
