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
 send_text(q);reveal(expected);last_turn(expected,submitted=submitted or q);capture(label);return history()[-1]
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from source_memory_fixture067 import Q,EXPECTED,URLS
send(Q,EXPECTED,"sourcememory067-research")
generic="Zapamiętane publiczne źródła"
send("Zapamietaj zrodlo S1 jako Omega na 1 dni","Zapamiętałem publiczne źródło","sourcememory067-save",generic)
adb("shell","am","force-stop","pl.localagent.ai.bob")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
result=send("Pokaz zapamietane zrodlo Omega","To zapis historyczny","sourcememory067-recall",generic)
assert URLS[0] in result["content"] and "UNVERIFIED_SNIPPET" not in result["content"]
send("Odswiez zapamietane zrodlo Omega","Ponownie odnalazłem 1/1","sourcememory067-refresh",generic)
send("Odswiez zapamietane zrodlo Omega","odnaleziono 0/1","sourcememory067-changed",generic)
send("Odswiez zapamietane zrodlo Omega","Nie potwierdziłem ponownego odczytu","sourcememory067-unavailable",generic)
send("Usun zapamietane zrodlo Omega","Usunąłem zapamiętane źródło","sourcememory067-drop",generic)
send("Pokaz zapamietane zrodlo Omega","Nie mam zapamiętanego publicznego źródła","sourcememory067-missing",generic)
print("PASS Android UI: saved real public evidence bookmark across restart, historical recall, exact refresh, changed/unavailable hold, removal",flush=True)
