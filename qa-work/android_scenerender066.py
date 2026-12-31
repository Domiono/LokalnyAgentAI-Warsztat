"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from scene_render_fixture066 import Q,LOAD,BAD,INVALID,FILES,verify_bundle,tamper

import struct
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
def archive(row,label):
 assert row.get("anchor",{}).get("kind")=="local_chat_history",row
 path=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",path),row
 data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+path)
 verify_bundle(data,FILES["prop.glb"]);(OUT/("scenerender066-"+label+".zip")).write_bytes(data);return data
bundle=archive(send(Q,"wyłącznie geometrię","scenerender066-bundle",False),"bundle")
# Transfer the actual Android-produced portable archive, no fake output.
for filename,data in (("render.zip",bundle),("invalid.zip",tamper(bundle))):
 f=OUT/filename;f.write_bytes(data);adb("push",str(f),"/sdcard/Documents/BobQA/"+filename)
row=send(BAD,"Nie przygotowałem renderu sceny","scenerender066-held-model",False);assert not row.get("archive") and not row.get("image")
row=send(INVALID,"Nie wczytałem","scenerender066-held-bundle",False);assert not row.get("archive") and not row.get("image")
second=archive(send(LOAD,"wyłącznie geometrię","scenerender066-import",False),"import")
assert verify_bundle(bundle,FILES["prop.glb"])[0]==verify_bundle(second,FILES["prop.glb"])[0]
for name,body in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)==body
print("PASS Android actual UI: portable source GLB recipe + explicitly geometry-only preview, original untouched, malformed model/hash held, same job import verified",flush=True)
