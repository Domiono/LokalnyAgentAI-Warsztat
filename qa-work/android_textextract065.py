"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from text_extract_fixture065 import ASCII_SOURCE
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
send("Stresc ten tekst w 2 zdaniach","Nie ma aktualnego tekstu","textextract065-no-prior",False)
send("Tekst do redakcji: "+ASCII_SOURCE,ASCII_SOURCE,"textextract065-source",False)
row=send("Stresc ten tekst w 2 zdaniach","2 wybranych oryginalnych zdań","textextract065-summary",False)
bullets=[x[2:] for x in row["content"].splitlines() if x.startswith("• ")]
assert len(bullets)==2 and all(x in ASCII_SOURCE for x in bullets),bullets
row=send("Wybierz zdania o silnikach elektrycznych z tekstu","2 wybranych oryginalnych zdań","textextract065-topic",False)
assert "Silniki elektryczne wykorzystuja energie." in row["content"] and "Silniki elektryczne wymagaja akumulatora." in row["content"]
assert "Dom ma okna." not in row["content"]
send("Pokaz zdania o pogodzie z tekstu","Nie znalazłem jednoznacznych zdań","textextract065-held",False)
row=send('W tekscie zamien "Dom" na "Budynek"',ASCII_SOURCE.replace("Dom","Budynek"),"textextract065-preserved",False)
assert row["content"]==ASCII_SOURCE.replace("Dom","Budynek")
print("PASS Android UI: model-free exact sentence extract, keyword topic, absent topic held and full source preserved for later edit",flush=True)
