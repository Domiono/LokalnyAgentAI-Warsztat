"""Actual disposable Android GLB mirror chat, project file fixture."""
import time,os,json,re,xml.etree.ElementTree as ET,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from glb_mirror_fixture067 import Q,Q2,BAD,FILES,verify
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,body in FILES.items():
 f=OUT/name;f.write_bytes(body);adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text):
 for _ in range(12):
  root=ET.fromstring(dump());found=next((x for x in root.iter("node") if text in x.get("text","")),None)
  if found is not None:return found
  scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(b+30),str(x),str(d-30),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing chat result")
def history():
 data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(data).find("string[@name='chat_history']").text)
def send(q,expected,label):
 send_exact(q);reveal(expected);last_turn(expected,submitted=q);capture(label);return history()[-1]
for _ in range(4):
 root=ET.fromstring(dump())
 if any("documentsui" in x.get("package","") for x in root.iter("node")):break
 tap(node("Projekt:"));time.sleep(4)
tap(wait_for(lambda r:next((x for x in r.iter("node") if "USE THIS FOLDER" in x.get("text","").upper() and x.get("enabled")=="true"),None)))
tap(wait_for(lambda r:next((x for x in r.iter("node") if x.get("text","").upper()=="ALLOW"),None)))
node("Projekt: BobQA")
for j,(q,k,idx) in enumerate(((Q,0,True),(Q2,2,False)),1):
 row=send(q,"Utworzyłem lustrzaną kopię GLB",f"glbmirror067-model{j}")
 assert row["anchor"]["kind"]=="project_read"
 archive=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",archive)
 data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+archive)
 verify(data,k,idx);(OUT/f"glbmirror067-model{j}.zip").write_bytes(data);assert row.get("image")
row=send(BAD,"Nie odbiłem modelu GLB","glbmirror067-held");assert not row.get("archive") and not row.get("image")
for name,body in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)==body
print("PASS Android actual baked GLB reflection, exact attributes/winding, unsupported held",flush=True)
