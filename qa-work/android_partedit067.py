"""Actual clean Android UI, ASCII equivalent Polish exact follow-ups and audited GLB archives."""
import time,os,json,re,xml.etree.ElementTree as ET,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from part_edit_fixture067 import BASE,HEIGHT,MOVE,BAD,SECOND,SECOND_EDIT,STALE,BRIDGE,BRIDGE_BAD,verify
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
 (OUT/f"partedit067-{label}.zip").write_bytes(data);return data
base=archive(send(BASE,"Zbudowałem model z opisu","original"),"original")
h=archive(send(HEIGHT,"2 części zależnych","height"),"height");verify(base,h,"height")
m=archive(send(MOVE,"2 części zależnych","move"),"move");verify(h,m,"move")
row=send(BAD,"Nie zmieniłem części modelu","held-move");assert not row.get("archive") and not row.get("image")
base2=archive(send(SECOND,"Utworzyłem własny model 3D","second"),"second")
e=archive(send(SECOND_EDIT,"1 części zależnych","second-edit"),"second-edit");verify(base2,e,"second")
send("Ile to 2+2?","4","unrelated")
row=send(STALE,"Nie zmieniłem części modelu","held-stale");assert not row.get("archive") and not row.get("image")
send(BRIDGE,"pełne pokrycie obu prostokątnych podpór","bridge")
row=send(BRIDGE_BAD,"Nie zmieniłem części modelu","held-bridge");assert not row.get("archive") and not row.get("image")
print("PASS Android actual arbitrary named part edits and verified geometry archives, no project/model/remote",flush=True)
