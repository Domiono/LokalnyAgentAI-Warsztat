"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from local_app_revision_fixture064 import CALC
from absolute_model_fixture064 import Q,EXPECTED,verify
FILES={}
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
send("Czy to jest sprawdzone?","Nie mam potwierdzonego wykonania narzędzia","resultscope065-none",False)
send(CALC,"Utworzyłem działający lokalnie kalkulator HTML koszt.html","resultscope065-program",False)
original=adb("exec-out","cat","/sdcard/Documents/BobQA/koszt.html")
send("Czy to sprawdziles?","plik programu ma dokładnie wygenerowane wcześniej bajty","resultscope065-program-proof",False)
assert adb("exec-out","cat","/sdcard/Documents/BobQA/koszt.html")==original
tamper=OUT/"tampered.txt";tamper.write_bytes(b"edited")
adb("push",str(tamper),"/sdcard/Documents/BobQA/koszt.html")
send("Czy to sprawdziles?","Nie potwierdziłem teraz bajtów poprzedniego programu","resultscope065-tamper",False)
assert adb("exec-out","cat","/sdcard/Documents/BobQA/koszt.html")==b"edited"
row=send(Q,EXPECTED,"resultscope065-model",False)
archive=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",archive),row
data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+archive)
r=verify(data);assert row["anchor"]["recipe"]==r
(OUT/"resultscope065-actual.zip").write_bytes(data)
send("Co dokladnie sprawdziles?","36 trójkątów) z poprawnie odczytaną strukturą","resultscope065-model-proof",False)
print("PASS Android UI: evidence scope distinguishes unverified conversation, current verified app bytes and tamper; actual GLB checked independently and scope stated, no false runtime claim",flush=True)
