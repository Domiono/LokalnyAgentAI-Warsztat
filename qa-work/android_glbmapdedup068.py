"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from glb_map_dedup_fixture068 import Q,BAD,SAME,fixtures,verify
FILES=fixtures()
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
from natural_chat import fold

def send(q,expected,label,preview=True):
 send_text(fold(q));reveal(expected);last_turn(expected,submitted=fold(q));capture(label)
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
row=send(Q,"Połączyłem 2 powtarzanych zapisów obrazów bezstratnie","glbmapdedup068-board",False)
assert row.get("anchor",{}).get("kind")=="project_read",row
archive=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",archive),row
data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+archive)
verify(data);(OUT/"glbmapdedup068-actual.zip").write_bytes(data)
# The export control is below a tall preview. Scroll down, not up.
for _ in range(10):
 root=ET.fromstring(dump())
 found=next((x for x in root.iter("node") if x.get("text")=="Zapisz model 3D (ZIP)"),None)
 if found is not None:break
 scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView")
 a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
 adb("shell","input","swipe",str(x),str(d-40),str(x),str(b+40),"450");time.sleep(1)
else:
 capture("export_unrevealed");raise RuntimeError("Missing export button below preview")
capture("glbmapdedup068-export")
row=send(BAD,"Nie przygotowałem kopii GLB","glbmapdedup068-held",False)
assert not row.get("image") and not row.get("archive")
row=send(SAME,"Nie znalazłem oddzielnie zapisanych","glbmapdedup068-unique",False)
assert not row.get("image") and not row.get("archive")
for name,body in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)==body
print("PASS Android UI: actual lossless GLB map payload dedup archive, every map and geom/UV byte identical, malformed/unique source held",flush=True)
