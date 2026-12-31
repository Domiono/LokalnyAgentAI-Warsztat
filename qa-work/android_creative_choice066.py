"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from creative_choice_fixture066 import SHARED,IMAGE,MATERIAL,UNKNOWN,INDEPENDENT,FILENAME,AMBIGUOUS_SHARED
from creative_choice066 import UNSUPPORTED
from creative_request066 import MULTI
import unicodedata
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
def ascii_text(q):
 return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
def ask(q,expected,label,kind=None):
 row=send(ascii_text(q),expected,label,False)
 if kind is not None:assert row.get("anchor",{}).get("kind")==kind,row
 return row
ask(SHARED,"Dwa możliwe rezultaty z tego samego opisu","creativechoice066-shared","creative_choice066")
row=ask("model 3D","Krzesło 3D z oparciem","creativechoice066-model","local_blender")
assert row.get("image")
ask(IMAGE,"1. obraz, 2. model 3D","creativechoice066-image-question","creative_choice066")
row=ask("1","Przygotowałem lokalny opis obrazu","creativechoice066-image","local_photo")
assert "lawki" in row["anchor"]["recipe"]["prompt"]
ask(MATERIAL,"1. tekstura PBR, 2. obraz","creativechoice066-material-question","creative_choice066")
ask("oba","Najpierw wybierz jeden rezultat","creativechoice066-both-held","creative_choice066")
row=ask("tekstura","256×256","creativechoice066-material","material")
assert row["anchor"]["material"]=="concrete" and row["anchor"]["size"]==256
ask(UNKNOWN,"Dwa możliwe rezultaty","creativechoice066-unknown","creative_choice066")
ask("model",UNSUPPORTED,"creativechoice066-unsupported","creative_choice066")
ask("obraz","Przygotowałem lokalny opis obrazu","creativechoice066-retry","local_photo")
assert not ask(INDEPENDENT,MULTI,"creativechoice066-independent-held").get("anchor")
assert not ask(FILENAME,MULTI,"creativechoice066-existing-file-held").get("anchor")
print("PASS Android UI: contextual single-subject clarification, real local three output paths, unsupported/independent/existing-file held",flush=True)
