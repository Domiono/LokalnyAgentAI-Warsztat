"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text):
 for i in range(20):
  root=ET.fromstring(dump())
  found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  y1,y2=(b+30,d-30) if i<10 else (d-30,b+30)
  adb("shell","input","swipe",str(x),str(y1),str(x),str(y2),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing actual chat text")
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
from android_input065 import send_exact as send_text

def send(q,expected,label):
 send_text(q);reveal(expected);last_turn(expected,submitted=q);capture(label);return history()[-1]
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from source_document_fixture066 import Q,URL,TXT,QUERY,EXPECTED
r=send(Q,"Sprawdziłem publiczne strony","sourcedocument066-research")
assert r["anchor"]["sources"]==[URL],r
send("Przeczytaj dokument Instrukcja PDF ze zrodla S1","Nie mam bezpiecznego odczytu tekstu PDF","sourcedocument066-pdf-hold")
r=send("Przeczytaj dokument Instrukcja TXT ze zrodla S1",EXPECTED,"sourcedocument066-doc")
assert r["anchor"]["url"]==TXT and '[wiersz 3] „Napięcie znamionowe' in r["content"] and "UNVERIFIED" not in r["content"],r
r=send("Znajdz w dokumencie napiecie","Nie pobierałem dokumentu ponownie","sourcedocument066-detail")
assert "[wiersz 3]" in r["content"] and "[wiersz 1]" not in r["content"],r
log=adb("logcat","-d","-s","BobSourceDocument066QA:I").decode()
assert log.count("search "+QUERY)==1 and log.count("read ")==2,log
print("PASS Android actual chat: named source document, real line positions, no reread or PDF execution",flush=True)
