"""Actual Android project selection and read-only static GLB scene bounds."""
import sys,time,re,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from glb_scene_fixture060 import FILES
from android_controls import adb,capture,dump,wait_for,node,tap,send_text,last_turn,OUT
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,data in FILES.items():
 local=OUT/name;local.write_bytes(data);adb("push",str(local),"/sdcard/Documents/BobQA/"+name)
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity")
time.sleep(8)
capture("before-picker")
for attempt in range(4):
 root=ET.fromstring(dump())
 if any("documentsui" in n.get("package","") for n in root.iter("node")):break
 tap(node("Projekt:"));time.sleep(4);capture("picker-attempt-"+str(attempt))
folder=node("BobQA");capture("saf-picker")
chooser=wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None),timeout=45)
tap(chooser)
confirmation=wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None),timeout=35)
tap(confirmation);node("Projekt: BobQA");capture("saf-granted")
def reveal(text):
 for _ in range(10):
  root=ET.fromstring(dump())
  found=next((n for n in root.iter("node") if text in n.get("text","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(b+30),str(x),str(d-30),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing actual chat text")
q="Sprawdz wymiary calej sceny GLB w pliku scene.glb"
send_text(q);reveal("6.000 × 2.000 × 2.000 m")
_,answer=last_turn("6.000 × 2.000 × 2.000 m",submitted=q)
assert "Minimum XYZ 1.000 × 1.000 × -1.000" in answer and "Instancje siatek 2" in answer and "przeliczone pozycje 6" in answer
capture("glbscene-good")
q="Sprawdz wymiary calej sceny GLB w pliku skinned.glb"
send_text(q);reveal("Nie potwierdziłem wymiarów sceny");capture("glbscene-held")
for name,data in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)==data
print("PASS Android actual UI: static selected scene indexed world positions, hierarchy, unsupported skin held, source unchanged",flush=True)
