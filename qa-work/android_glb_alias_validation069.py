"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from glb_alias_validation_fixture069 import Q,BAD,LIMIT,CORRUPT,make,verify_bundle
FILES=make()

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
# DocumentsUI can ignore EXTRA_INITIAL_URI after a fresh emulator launch.
# Never grant the device root (disabled by Android); navigate the actual
# synthetic Documents/BobQA tree and verify its breadcrumb before granting.
def picker_location(root):
 rows=[n for n in root.iter("node") if "documentsui" in n.get("package","")]
 for n in rows:
  if n.get("resource-id","").endswith(":id/breadcrumb_text") and n.get("text")=="BobQA":return ("ready",n)
 for label in ("BobQA","Documents"):
  for n in rows:
   if n.get("resource-id")=="android:id/title" and n.get("text")==label and n.get("enabled")=="true":return (label,n)
for _ in range(3):
 where,item=wait_for(picker_location)
 if where=="ready":break
 tap(item);time.sleep(2)
else:raise AssertionError("Synthetic BobQA folder not opened")
tap(wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("resource-id")=="android:id/button1" and n.get("text","").casefold()=="use this folder" and n.get("enabled")=="true" and n.get("clickable")=="true"),None)))
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)))
node("Projekt: BobQA")
def archive(row,label):
 assert row.get("anchor",{}).get("kind")=="local_chat_history",row
 path=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",path),row
 data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+path)
 verify_bundle(data,FILES["prop.glb"]);(OUT/("glbalias069-"+label+".zip")).write_bytes(data);return data
bundle=archive(send(Q,"wyłącznie geometrię","glbalias069-bundle",False),"bundle")
for i,q in enumerate((BAD,LIMIT,CORRUPT)):
 row=send(q,"Nie przygotowałem renderu sceny","glbalias069-held-"+str(i),False);assert not row.get("archive") and not row.get("image")
for name,body in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)==body
print("PASS Android native actual UI portable shared texture alias GLB archive original, bad MIME/texel bound/corrupt source held",flush=True)
