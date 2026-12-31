"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from portable_routine_fixture067 import *
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,data in (("Dane.csv",CSV),("Config.json",JSON)):
 f=OUT/name;f.write_bytes(data);adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
package=OUT/"BobRutyny.json";package.write_bytes(python_export());adb("push",str(package),"/sdcard/Documents/BobQA/BobRutyny.json")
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
label="Przenoszenie zapamiętanych rutyn projektu"
send(LIST,"Rutyny wybranego projektu: 0","portableroutines067-empty")
send(IMPORT,"2 nowych, 0","portableroutines067-import-python",label)
send(IMPORT,"0 nowych, 2","portableroutines067-identical",label)
result=send(RUN,"Suma: 12","portableroutines067-run")["content"];assert "JSON: 1." in result
export_android=EXPORT.replace("BobRutyny.json","BobAndroidRutyny.json")
send(export_android,"Wyeksportowałem sprawdzone rutyny","portableroutines067-export-android",label)
data=adb("exec-out","cat","/sdcard/Documents/BobQA/BobAndroidRutyny.json");python_import(data)
(OUT/"BobAndroidRutyny.json").write_bytes(data)
send(export_android,"Nie nadpisałem istniejącego","portableroutines067-no-overwrite",label)
assert adb("exec-out","cat","/sdcard/Documents/BobQA/BobAndroidRutyny.json")==data
f=OUT/"Dane.csv";f.write_bytes(b"Nazwa;Cena\nA;brak\n");adb("push",str(f),"/sdcard/Documents/BobQA/Dane.csv")
send(IMPORT,"Nie przeniosłem rutyn","portableroutines067-schema-held",label)
print("PASS Android UI cross-runtime: Python actual routine export imported to fresh Android; Android actual export imported to fresh Python project with changed values; no overwrite, incompatible result held",flush=True)
