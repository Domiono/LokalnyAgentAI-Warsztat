"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from intent_retrieve_fixture066 import *
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,data in (("Dane.csv",CSV),("Archiwum.csv",CSV),("Config.json",JSON),("Raport.txt",b"report")):
 f=OUT/name;f.write_bytes(data);adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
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
def send(q,expected,label,submitted=None):
 send_text(q);reveal(expected);last_turn(expected,submitted=submitted or q);capture(label)
 return history()[-1]
for attempt in range(4):
 root=ET.fromstring(dump())
 if any("documentsui" in n.get("package","") for n in root.iter("node")):break
 tap(node("Projekt:"));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None)))
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)))
node("Projekt: BobQA")
generic="Poprawka intencji projektu"
for i,(label,target) in enumerate(LESSONS):
 send("Naucz sie poprawki intencji: "+label+" => "+target,"Zapamiętałem poprawkę intencji","readfeedback067-learn-"+str(i),generic)
query="Znajdz podobny odczyt: Ile obrotow w kwartale?"
label="Podobne zapamiętane odczyty projektu"
fb="Wybory zapamiętanych odczytów"
original=send(query,"Podobne zapamiętane odczyty","readfeedback067-initial",label)["content"]
assert "1. "+LESSONS[0][0] in original
send("Wybierz zapamietany odczyt 2","Wybrany zapamiętany odczyt","readfeedback067-select",label)
send("Ten zapamietany odczyt byl trafny","Nie zapisałem wyboru","readfeedback067-no-proof",fb)
send(query,"Podobne zapamiętane odczyty","readfeedback067-query",label)
send("Wybierz zapamietany odczyt 2","Wybrany zapamiętany odczyt","readfeedback067-select2",label)
send(LESSONS[3][1],"Suma: 12","readfeedback067-read")
send("Ten zapamietany odczyt byl trafny","Zapamiętałem trafny wybór","readfeedback067-accepted",fb)
adb("shell","am","force-stop","pl.localagent.ai.bob")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
node("Projekt: BobQA")
ranked=send(query,"wcześniej potwierdzony wybór","readfeedback067-ranked",label)["content"]
assert "1. "+LESSONS[3][0] in ranked
send("Wybierz zapamietany odczyt 2","Wybrany zapamiętany odczyt","readfeedback067-other",label)
send("Odrzuc te zapamietana propozycje","Zapamiętałem odrzucenie","readfeedback067-rejected",fb)
ranked=send(query,"Pominąłem 1","readfeedback067-suppressed",label)["content"]
assert "1. "+LESSONS[3][0] in ranked and "2. "+LESSONS[0][0] not in ranked
send("Pokaz wybory zapamietanych odczytow","trafne 1, odrzucone 1","readfeedback067-list",fb)
send("Usun wybory zapamietanych odczytow","Usunąłem wybory","readfeedback067-clear",fb)
answer=send(query,"Podobne zapamiętane odczyty","readfeedback067-reset",label)["content"]
assert "1. "+LESSONS[0][0] in answer and "wcześniej potwierdzony wybór" not in answer
print("PASS Android UI: feedback changes rank only after actual matching read, rejection suppresses exact context, restart and clear verified",flush=True)
