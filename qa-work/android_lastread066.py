"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from intent_corrections_fixture066 import *
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,data in (("Dane.csv",CSV),("Nowe.csv",CSV2),("Config.json",JSON)):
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
teach="Zapamietaj ten odczyt jako: "+PHRASE
send(teach,"Nie zapamiętałem ostatniego odczytu","lastread066-no-context",generic)
send(TARGET,"Suma: 12","lastread066-before-change")
f=OUT/"Dane.csv";f.write_bytes(CSV2);adb("push",str(f),"/sdcard/Documents/BobQA/Dane.csv")
send(teach,"Nie zapamiętałem ostatniego odczytu","lastread066-changed",generic)
send(TARGET,"Suma: 20","lastread066-before-intervening")
send("Jak masz na imie?","Bob","lastread066-intervening")
send(teach,"Nie zapamiętałem ostatniego odczytu","lastread066-held",generic)
send(TARGET,"Suma: 20","lastread066-valid")
send(teach,"Zapamiętałem skrót ostatniego odczytu","lastread066-learned",generic)
adb("shell","am","force-stop","pl.localagent.ai.bob")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
node("Projekt: BobQA")
result=send(PHRASE,"Zalecany odczyt","lastread066-recommend")
assert TARGET in result["content"] and "Suma: 20" not in result["content"] and "Jeszcze nie odczytuję zawartości" in result["content"]
send(TARGET,"Suma: 20","lastread066-explicit")
send(teach,"Taka poprawka już istnieje","lastread066-collision",generic)
send(REMOVE,"Usunąłem poprawkę intencji","lastread066-drop")
assert adb("exec-out","cat","/sdcard/Documents/BobQA/Dane.csv")==CSV2
print("PASS Android UI: learn verified last read, changed/intervening contexts held, persistent recommendation only and collision/drop",flush=True)
