"""Actual disposable Android conversation: two unrelated natural-language scenes."""
import time,os,json,re,xml.etree.ElementTree as ET,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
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

# Separate local-first regression smoke: actual ordinary chair creation, all-wood
# revision and actual system picker save. No QA injection or external workflow.
from model_material_fixture067 import BASE as CHAIR_BASE,ASCII_EDIT_WOOD,verify as verify_chair
import hashlib,shlex
pkg="pl.localagent.ai.bob";target="BobQA068-chair-wood.zip"
def paths():return [x for x in adb("shell","find","/sdcard/Download","/sdcard/Documents","-name",target).decode().splitlines() if x.startswith("/sdcard/")]
def internal(row):
 assert row["anchor"]["kind"]=="local_blender" and row.get("image")
 name=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",name)
 data=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)
 assert hashlib.sha256(data).hexdigest()+".zip"==name
 return name,data
def button_latest():
 # Scroll to the bottom first so a preceding chair archive is not selected.
 for _ in range(3):
  root=ET.fromstring(dump());scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2;adb("shell","input","swipe",str(x),str(d-35),str(x),str(b+35),"450");time.sleep(.6)
 for _ in range(12):
  r=ET.fromstring(dump())
  hits=[x for x in r.iter("node") if x.get("text")=="Zapisz model 3D (ZIP)"]
  if hits:return hits[-1]
  scroll=next(x for x in r.iter("node") if x.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-35),str(x),str(b+35),"450");time.sleep(1)
 raise AssertionError("Missing visible ZIP export button")
air=adb("shell","settings","get","global","airplane_mode_on").strip()
wifi=adb("shell","settings","get","global","wifi_on").strip()
mobile=adb("shell","settings","get","global","mobile_data").strip()
try:
 # Disposable emulator only. Explicit physical offline setting; restore settings.
 adb("shell","cmd","connectivity","airplane-mode","enable")
 adb("shell","svc","wifi","disable");adb("shell","svc","data","disable")
 assert adb("shell","settings","get","global","airplane_mode_on").strip()==b"1"
 adb("shell","mkdir","-p","/sdcard/Documents","/sdcard/Download")
 for path in paths():adb("shell","rm","-f",path)
 base_row=send(CHAIR_BASE,"Utworzyłem rzeczywisty GLB lokalnie","scenegoal068-offline-chair")
 _,base=internal(base_row)
 revised=send(ASCII_EDIT_WOOD,"drewno we wszystkich 8 częściach","scenegoal068-offline-wood")
 assert "Zachowałem dokładne wymiary" in revised["content"]
 name,source=internal(revised);verify_chair(source,"chair",base)
 # The visible save control is the real ACTION_CREATE_DOCUMENT route.
 tap(button_latest())
 def picker_field(root):
  return next((n for n in root.iter("node") if "documentsui" in n.get("package","") and n.get("class")=="android.widget.EditText" and n.get("enabled")=="true"),None)
 edit=wait_for(picker_field);tap(edit);adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");adb("shell","input","text",shlex.quote(target))
 wait_for(lambda r:picker_field(r) if picker_field(r) is not None and picker_field(r).get("text")==target else None)
 save=wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("enabled")=="true" and n.get("text","").upper() in ("SAVE","ZAPISZ")),None))
 capture("scenegoal068-chair-save-dialog");tap(save);node("Model zapisany.")
 found=paths();assert len(found)==1,found
 output=adb("exec-out","cat",found[0]);assert output==source and hashlib.sha256(output).hexdigest()+".zip"==name
 verify_chair(output,"chair",base)
 assert adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)==source
 (OUT/"scenegoal068-offline-chair-saved.zip").write_bytes(output)
 capture("scenegoal068-chair-saved")
 print("PASS offline ordinary chair all-wood edit actual DocumentsUI ZIP save; identical bytes",len(output),hashlib.sha256(output).hexdigest(),flush=True)
finally:
 adb("shell","cmd","connectivity","airplane-mode","enable" if air==b"1" else "disable")
 adb("shell","svc","wifi","enable" if wifi==b"1" else "disable")
 adb("shell","svc","data","enable" if mobile==b"1" else "disable")
