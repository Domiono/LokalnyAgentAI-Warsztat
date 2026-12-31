"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from wav_trim_follow_fixture068 import FILES,PRE,CONTROL,POST,EXPECTED,STEREO,OUT as COPY_NAME,TAMPER
import unicodedata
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
 typed=ascii_text(q);assert typed and typed.isascii()
 send_text(typed);reveal(expected);last_turn(expected,submitted=typed);capture(label)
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
def ascii_text(q):
 return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
def checkpoint():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='local_wav_receipt068']").text)
def output(name):return adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)
def exists(name):return name.encode() in adb("shell","ls","/sdcard/Documents/BobQA")
for i,(q,e) in enumerate(PRE):
 send(q,e,"wavtrimfollow068-pre-"+str(i),False)
 if i<3:assert not exists(COPY_NAME)
assert output(COPY_NAME)==EXPECTED and output("Nagranie.wav")==FILES["Nagranie.wav"]
row=checkpoint();assert row["phase"]=="verified" and row["spec"]["format"]=="wav" and row["spec"]["frames"]==4 and row["spec"]["lead"]==2 and row["spec"]["tail"]==3 and row["spec"]["rate"]==8000 and row["spec"]["channels"]==1
stamp=adb("shell","stat","-c","%Y","/sdcard/Documents/BobQA/"+COPY_NAME)
for i,(q,e) in enumerate(CONTROL):
 send(q,e,"wavtrimfollow068-control-"+str(i),False)
 assert checkpoint()==row and adb("shell","stat","-c","%Y","/sdcard/Documents/BobQA/"+COPY_NAME)==stamp
changed=OUT/"tampered-copy.wav";changed.write_bytes(TAMPER);adb("push",str(changed),"/sdcard/Documents/BobQA/"+COPY_NAME)
send("Sprawdź zapis kopii WAV","Nie potwierdziłem trwałego zapisu","wavtrimfollow068-tamper",False)
assert checkpoint()["phase"]=="blocked" and output(COPY_NAME)==TAMPER
send("Odrzuć zapis kopii WAV","Odrzuciłem tylko lokalny zapis","wavtrimfollow068-discard",False)
assert output(COPY_NAME)==TAMPER
for i,(q,e) in enumerate(POST):
 row=send(q,e,"wavtrimfollow068-post-"+str(i),False)
 if i<3:assert not exists("Wynik.wav")
 if i==1:assert "1. Nagranie.wav" in row["content"] and "2. Stereo.wav" in row["content"],row
assert output("Wynik.wav")==STEREO and checkpoint()["spec"]["channels"]==2
assert {n:output(n) for n in FILES}==FILES and output(COPY_NAME)==TAMPER
print("PASS Android UI: natural WAV goal, copy consent, retained PCM bytes, stable receipt recovery and no overwrite",flush=True)
