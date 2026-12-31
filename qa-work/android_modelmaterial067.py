"""Actual clean Android UI, ASCII equivalent Polish exact follow-ups and audited GLB archives."""
import time,os,json,re,xml.etree.ElementTree as ET,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from model_material_fixture067 import BASE,ASCII,ASCII2,TABLE,TABLE2,BAD,EDIT_METAL,ASCII_EDIT_WOOD,STALE,verify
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
def archive(row,label):
 assert row["anchor"]["kind"]=="local_blender" and row.get("image")
 name=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",name)
 data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+name)
 (OUT/f"modelmaterial067-{label}.zip").write_bytes(data);return data
base=archive(send(BASE,"Utworzyłem rzeczywisty GLB lokalnie","original"),"original")
for i,q in enumerate((ASCII,ASCII2),1):
 row=send(q,"drewno we wszystkich 8 częściach",f"chair{i}");assert "Zachowałem dokładne wymiary" in row["content"]
 new=archive(row,f"chair{i}");verify(new,"chair",base);base=new
mid=archive(send(EDIT_METAL,"metal we wszystkich 8 częściach","chair-metal"),"chair-metal");verify(mid,"chair_metal",base)
new=archive(send(ASCII_EDIT_WOOD,"drewno we wszystkich 8 częściach","chair-edit-wood"),"chair-edit-wood");verify(new,"chair",mid)
send("Ile to 2+2?","4","unrelated")
for q in (STALE,"Zmien krzeslo na drewniane"):
 row=send(q,"Nie potwierdziłem aktualnego modelu","stale");assert not row.get("archive") and not row.get("image")
base=archive(send(TABLE,"Materiał główny: metal","table1"),"table1");verify(base,"table_metal")
new=archive(send(TABLE2,"Materiał główny: drewno","table2"),"table2");verify(new,"table_wood",base)
row=send(BAD,"Nie zmieniłem materiału modelu","held");assert not row.get("archive") and not row.get("image")
print("PASS Android actual chair material follow-ups, unchanged geometry, all wooden GLB textures, two mixed object variants, no repo or folder",flush=True)
