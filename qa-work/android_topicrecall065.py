"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
FILES={}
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
ptext="Silniki elektryczne sa ciche.";qtext="Silniki elektryczne wymagaja baterii."
send("Wrocmy do tematu silnikow elektrycznych","Nie widzę pasującej zwykłej rozmowy","topicrecall065-missing",False)
send("Tekst do redakcji: "+ptext,ptext,"topicrecall065-first",False)
send("Tekst do redakcji: "+qtext,qtext,"topicrecall065-second",False)
send("Tekst do redakcji: Ogrod ma kwiaty.","Ogrod ma kwiaty.","topicrecall065-unrelated",False)
row=send("Przypomnij rozmowe o silnikach elektrycznych","kilka rozmów","topicrecall065-choice",False)
assert ptext in row["content"] and qtext in row["content"],row
row=send("2",ptext,"topicrecall065-selected",False)
assert qtext not in row["content"] and "Przywołana wcześniejsza rozmowa" in row["content"],row
row=send("Otworz przypomniany tekst",ptext,"topicrecall065-open",False)
assert row["content"]==ptext
row=send('W tekscie zamien "ciche" na "spokojne"',ptext.replace("ciche","spokojne"),"topicrecall065-edit",False)
assert row["content"]==ptext.replace("ciche","spokojne")
print("PASS Android UI: exact topic recall, explicit ambiguous choice and restored text revision",flush=True)
