"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from portable_lessons_fixture066 import *
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,data in (("Dane.csv",CSV),("Nowe.csv",CSV2),("Config.json",JSON)):
 f=OUT/name;f.write_bytes(data);adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
package=OUT/"BobOdczyty.json";package.write_bytes(python_export());adb("push",str(package),"/sdcard/Documents/BobQA/BobOdczyty.json")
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
label="Przenoszenie zapamiętanych odczytów projektu"
send(LIST,"Nie mam zapisanych","portable066-empty")
send(IMPORT,"2 nowych, 0","portable066-import-python",label)
send(IMPORT,"0 nowych, 2","portable066-identical",label)
result=send(PHRASE,"Zalecany odczyt","portable066-recommend")["content"]
assert TARGET in result and "Suma:" not in result
send(TARGET,"Suma: 12","portable066-explicit")
export_android=EXPORT.replace("BobOdczyty.json","BobAndroid.json")
send(export_android,"Wyeksportowałem sprawdzone","portable066-export-android",label)
data=adb("exec-out","cat","/sdcard/Documents/BobQA/BobAndroid.json")
python_import(data)
(OUT/"BobAndroid.json").write_bytes(data)
send(export_android,"Nie nadpisałem istniejącego","portable066-no-overwrite",label)
assert adb("exec-out","cat","/sdcard/Documents/BobQA/BobAndroid.json")==data
f=OUT/"Dane.csv";f.write_bytes(b"Nazwa;Cena\nA;brak\n");adb("push",str(f),"/sdcard/Documents/BobQA/Dane.csv")
send(IMPORT,"Nie przeniosłem odczytów","portable066-schema-held",label)
print("PASS Android UI cross-runtime: Python actual export imported to fresh Android; Android actual export imported to fresh Python project with changed values; no overwrite, incompatible result held",flush=True)
