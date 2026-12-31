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
send('W tekscie zamien "Jan" na "Marek"',"Nie ma aktualnego tekstu","textworkshop065-no-context",False)
original="Jan ma kota. Jan ma psa."
row=send("Tekst do redakcji: "+original,original,"textworkshop065-original",False)
assert row["content"]==original and row["anchor"]["kind"]=="writing"
row=send('W tekscie zamien "Jan" na "Marek"',"Fragment występuje więcej niż raz","textworkshop065-held",False)
assert row["anchor"]["kind"]=="text_repair065"
revised="Marek ma kota. Marek ma psa."
row=send('W tekscie zamien wszedzie "Jan" na "Marek"',revised,"textworkshop065-revised",False)
assert row["content"]==revised
first_revision=row["anchor"]["draft_version065"]
row=send('Dodaj na koncu tekstu "Koniec."',revised,"textworkshop065-append",False)
assert row["content"]==revised+"\n\nKoniec."
row=send("Usun z tekstu akapit 2",revised,"textworkshop065-paragraph",False)
assert row["content"]==revised and row["anchor"]["draft_version065"]!=first_revision
row=send("Cofnij zmiane tekstu","Koniec.","textworkshop065-undo",False)
assert row["content"]==revised+"\n\nKoniec."
row=send("Cofnij zmiane tekstu",revised,"textworkshop065-undo2",False)
assert row["content"]==revised and row["anchor"]["draft_version065"]==first_revision
row=send("Cofnij zmiane tekstu",original,"textworkshop065-undo3",False)
assert row["content"]==original
print("PASS Android UI: explicit drafting, exact replacement after ambiguity, append/paragraph and undo chain without model or file creation",flush=True)
