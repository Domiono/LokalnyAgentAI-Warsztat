"""Actual disposable Android conversation: two unrelated natural-language scenes."""
import time,os,json,re,xml.etree.ElementTree as ET,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from footprint_fixture069 import *
from natural_chat import fold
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
def save(row,label):
 assert row["anchor"]["kind"]=="local_blender" and row.get("image")
 archive=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",archive)
 data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+archive)
 (OUT/f"footprint069-{label}.zip").write_bytes(data)
 for _ in range(12):
  root=ET.fromstring(dump());hits=[x for x in root.iter("node") if x.get("text")=="Zapisz model 3D (ZIP)"]
  if hits:break
  scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2;adb("shell","input","swipe",str(x),str(d-40),str(x),str(b+40),"450");time.sleep(1)
 else:raise AssertionError("Missing chat ZIP save")
 capture(f"footprint069-{label}-export")
 return data
def create(q,label):
 row=send(fold(q),"Utworzyłem własny model 3D" if q==FRAME else "Utworzyłem lokalny model 3D z więzów",f"footprint069-{label}")
 return save(row,label)
def edit(q,old,label):
 row=send(fold(q),"Zmieniłem obrys części",f"footprint069-{label}")
 data=save(row,label);proof=verify(old,data,label);anchor=row["anchor"]["footprint069"]
 assert anchor["artifact_sha256"]==proof["artifact_sha256"] and anchor["supports"]==proof["supports"] and anchor["model_invoked"] is False
 assert row["anchor"]["previous_sketch"]==anchor["source_revision"]
 return data
def held(q,label):
 row=send(fold(q),"Nie zmieniłem obrysu części",f"footprint069-{label}")
 assert not row.get("archive") and not row.get("image")
edit(WIDE,create(TABLE,"table-before"),"wide")
edit(DEEP,create(FRAME,"frame-before"),"deep")
for q,b,label in ((TABLE,SHRINK,"bad-width"),(STAND,BADBASE,"bad-base")):
 create(q,label+"-before");held(b,label)
create(TABLE,"stale-before");send(fold("Oblicz 2+3"),"5","footprint069-unrelated");held(WIDE,"stale")
print("PASS Android actual footprint edit, support edge constraints, materials and holds",flush=True)
