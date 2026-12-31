"""Actual disposable Android conversation: two unrelated natural-language scenes."""
import time,os,json,re,xml.etree.ElementTree as ET,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from parametric_revision_fixture069 import *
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
ANS={"box":"Utworzyłem otwarty pojemnik","arch":"Utworzyłem łuk półkolisty","helix":"Utworzyłem spiralną pochylnię","elbow":"Utworzyłem zakrzywiony kanał","loft":"Utworzyłem pustą bryłę","panel":"Utworzyłem płytę perforowaną"}
def save(row,label):
 assert row["anchor"]["kind"]=="local_chat_history" and row.get("image")
 archive=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",archive);data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+archive)
 (OUT/f"parametricrevision069-{label}.zip").write_bytes(data)
 for _ in range(12):
  root=ET.fromstring(dump());hits=[x for x in root.iter("node") if x.get("text")=="Zapisz model 3D (ZIP)"]
  if hits:break
  scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2;adb("shell","input","swipe",str(x),str(d-40),str(x),str(b+40),"450");time.sleep(1)
 else:raise AssertionError("Missing chat ZIP save")
 capture(f"parametricrevision069-{label}-export");return data
def create(q,kind,label):
 row=send(fold(q),ANS[kind],label);return save(row,label),row["archive"]
def held(q,label):
 row=send(fold(q),"Nie zmieniłem wymiaru",label);assert not row.get("archive") and not row.get("image")
for case in CASES:
 label,source,q,kind,*_=case
 if source:old,oldname=create(source,kind,label+"-before")
 row=send(fold(q),"Zmieniłem tylko wskazany parametr modelu",label);new=save(row,label);proof=verify(old,new,case);anchor=row["anchor"]["parametric_revision069"]
 for k in proof:assert anchor[k]==proof[k],(k,anchor[k],proof[k])
 assert anchor["model_invoked"] is False
 assert adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+oldname)==old
 old=new;oldname=row["archive"]
create(panel.Q1,"panel","margin-before");held("Zmień średnicę otworów na 19 cm","margin")
create(arch.Q1,"arch","incompatible-before");held(BAD_INCOMPATIBLE,"incompatible")
create(box.Q1,"box","invalid-before");held(BAD_RADIUS,"invalid")
create(box.Q1,"box","stale-before");send(fold("Oblicz 2+3"),"5","unrelated");held(BAD_STALE,"stale")
print("PASS Android nine actual parameter edits, six geometry families and hold guards",flush=True)
