"""Actual disposable Android conversation: two unrelated natural-language scenes."""
import time,os,json,re,xml.etree.ElementTree as ET,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from append_part_fixture069 import *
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
 (OUT/f"appendpart069-{label}.zip").write_bytes(data)
 for _ in range(12):
  root=ET.fromstring(dump());hits=[x for x in root.iter("node") if x.get("text")=="Zapisz model 3D (ZIP)"]
  if hits:break
  scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2;adb("shell","input","swipe",str(x),str(d-40),str(x),str(b+40),"450");time.sleep(1)
 else:raise AssertionError("Missing chat ZIP save")
 capture(f"appendpart069-{label}-export")
 return data
def create(q,label):
 row=send(fold(q),"Utworzyłem lokalny model 3D z więzów",f"appendpart069-{label}")
 return save(row,label)
def edit(q,old,label):
 row=send(fold(q),"Dodałem",f"appendpart069-{label}")
 data=save(row,label);proof=verify(old,data,label);anchor=row["anchor"]["append_part069"]
 assert anchor["artifact_sha256"]==proof["artifact_sha256"] and anchor["support"]==proof["support"] and anchor["added"]==proof["added"] and anchor["model_invoked"] is False
 assert row["anchor"]["previous_sketch"]==anchor["source_revision"]
 return data
def held(q,label):
 row=send(fold(q),"Nie dodałem części do modelu",f"appendpart069-{label}")
 assert not row.get("archive") and not row.get("image")
row=edit(ROW,create(TABLE,"table-before"),"row")
offset=edit(OFFSET,row,"offset");edit(UP,offset,"up")
create(TABLE,"collision-before");send(fold(ROW),"Dodałem","collision-row");held(COLLISION,"collision")
create(TABLE,"span-before");held(BADSPAN,"span")
create(TABLE,"missing-before");held(BADMISSING,"missing")
create(TABLE,"stale-before");send(fold("Oblicz 2+3"),"5","appendpart069-unrelated");held(ROW,"stale")
print("PASS Android actual appending parts, repeated revisions and validated contacts/materials; all holds",flush=True)
