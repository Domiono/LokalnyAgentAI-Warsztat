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
send(SAVE,"Zapamiętałem poprawkę intencji","intenthealth067-learned",generic)
send(SECOND_SAVE,"Zapamiętałem poprawkę intencji","intenthealth067-second",generic)
audit="Sprawdz wszystkie zapamietane odczyty projektu"
send(audit,"Potwierdzone 2/2; wstrzymane 0","intenthealth067-initial")
f=OUT/"Dane.csv";f.write_bytes(b"Nazwa;Inna\nA;5\n");adb("push",str(f),"/sdcard/Documents/BobQA/Dane.csv")
send(audit,"Potwierdzone 1/2; wstrzymane 1","intenthealth067-invalid")
adb("shell","am","force-stop","pl.localagent.ai.bob")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
node("Projekt: BobQA")
send(PHRASE,"Nie proponuję go","intenthealth067-held")
send("Znajdz podobny odczyt: Ile obrotow w kwartale?","Nie proponuję go","intenthealth067-context-held","Podobne zapamiętane odczyty projektu")
send(SECOND,"Zalecany odczyt","intenthealth067-unaffected")
f.write_bytes(CSV2);adb("push",str(f),"/sdcard/Documents/BobQA/Dane.csv")
send(PHRASE,"Nie proponuję go","intenthealth067-explicit-reaudit")
send(audit,"Potwierdzone 2/2; wstrzymane 0","intenthealth067-valid-again")
result=send(PHRASE,"Zalecany odczyt","intenthealth067-recommend")["content"]
assert TARGET in result and "Suma:" not in result
send(TARGET,"Suma: 20","intenthealth067-manual")
send("Usun wyniki audytu odczytow projektu","Usunąłem wyniki audytu","intenthealth067-clear")
send("Pokaz wyniki audytu odczytow projektu","bez audytu 2","intenthealth067-cleared")
print("PASS Android UI: read audit detects changed schema, persisted exact/contextual hold, unrelated valid mapping usable, explicit re-audit recovery",flush=True)
