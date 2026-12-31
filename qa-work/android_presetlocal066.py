"""Actual fresh disposable Android chat: no selected project, model or GitHub."""
import time,os,json,re,xml.etree.ElementTree as ET,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from preset_local_fixture066 import ASCII,verify
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
# Initial clean app: no selecting a source folder, no repository setup.
capture("presetlocal066-before")
send_exact(ASCII)
def reveal(text):
 for _ in range(12):
  root=ET.fromstring(dump())
  found=next((x for x in root.iter("node") if text in x.get("text","")),None)
  if found is not None:return found
  scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(b+30),str(x),str(d-30),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing chat result")
reveal("Utworzyłem rzeczywisty GLB lokalnie");last_turn("Utworzyłem rzeczywisty GLB lokalnie",submitted=ASCII);capture("presetlocal066-chair")
raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
prefs=ET.fromstring(raw);row=json.loads(prefs.find("string[@name='chat_history']").text)[-1]
assert row["anchor"]["kind"]=="local_blender" and row["anchor"]["recipe"]["name"]=="chair",row
archive=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",archive),row
data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+archive)
verify(data);(OUT/"presetlocal066-chair.zip").write_bytes(data)
assert row.get("image")
for _ in range(12):
 root=ET.fromstring(dump());found=next((x for x in root.iter("node") if x.get("text")=="Zapisz model 3D (ZIP)"),None)
 if found is not None:break
 scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView")
 a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
 adb("shell","input","swipe",str(x),str(d-35),str(x),str(b+35),"450");time.sleep(1)
else:raise RuntimeError("Missing export button")
capture("presetlocal066-export")
print("PASS Android actual local chair without selecting folder or configuring repo; real validated GLB+ZIP",flush=True)
