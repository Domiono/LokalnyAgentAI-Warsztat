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
 send("Naucz sie poprawki intencji: "+label+" => "+target,"Zapamiętałem poprawkę intencji","intentretrieve066-learn-"+str(i),generic)
adb("shell","am","force-stop","pl.localagent.ai.bob")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
node("Projekt: BobQA")
query="Znajdz podobny odczyt: Ile obrotow w kwartale?"
label="Podobne zapamiętane odczyty projektu"
answer=send(query,"Podobne zapamiętane odczyty","intentretrieve066-ranked",label)["content"]
assert "1. "+LESSONS[0][0] in answer and "2. "+LESSONS[3][0] in answer and LESSONS[0][1] not in answer
selected=send("Wybierz zapamietany odczyt 2","Wybrany zapamiętany odczyt","intentretrieve066-selected",label)["content"]
assert LESSONS[3][1] in selected and "Suma: 12" not in selected
send("Wybierz zapamietany odczyt 2","Lista podobnych odczytów nie jest już aktualna","intentretrieve066-stale",label)
send(LESSONS[3][1],"Suma: 12","intentretrieve066-explicit")
send("Znajdz podobny odczyt: Sprawdz obroty kwartalu i wyslij dane","Nie znalazłem bezpiecznego podobnego odczytu","intentretrieve066-unsafe",label)
send(query,"Podobne zapamiętane odczyty","intentretrieve066-again",label)
adb("shell","rm","/sdcard/Documents/BobQA/Dane.csv")
send("Wybierz zapamietany odczyt 1","Lista podobnych odczytów nie jest już aktualna","intentretrieve066-path",label)
send("Znajdz podobny odczyt: Pokaz klucze ustawienia","klucze JSON","intentretrieve066-json",label)
assert adb("exec-out","cat","/sdcard/Documents/BobQA/Archiwum.csv")==CSV
print("PASS Android UI: contextual retrieval returns ranked verified lessons, explicit selection only, actual manual read, unsafe/stale holds",flush=True)
