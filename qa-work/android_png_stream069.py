"""Actual Android SAF project: maximum-pixel RGBA exact counts, malformed held."""
import os,sys,time,json,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from png_stream_fixture069 import ui_fixture
from android_controls import adb,node,tap,dump,wait_for,capture,last_turn,OUT
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
files,counts,box=ui_fixture();adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,data in files.items():
 path=OUT/name;path.write_bytes(data);adb("push",str(path),"/sdcard/Documents/BobQA/"+name)
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
try:
 for _ in range(4):
  if any("documentsui" in n.get("package","") for n in ET.fromstring(dump()).iter("node")):break
  tap(node("Projekt:"));time.sleep(2)
 def location(root):
  rows=[n for n in root.iter("node") if "documentsui" in n.get("package","")]
  for n in rows:
   if n.get("resource-id","").endswith(":id/breadcrumb_text") and n.get("text")=="BobQA":return ("ready",n)
  for label in ("BobQA","Documents"):
   for n in rows:
    if n.get("resource-id")=="android:id/title" and n.get("text")==label and n.get("enabled")=="true":return (label,n)
 for _ in range(3):
  where,n=wait_for(location)
  if where=="ready":break
  tap(n);time.sleep(2)
 else:raise AssertionError("Synthetic BobQA folder missing")
 tap(wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("resource-id")=="android:id/button1" and n.get("text","").casefold()=="use this folder" and n.get("enabled")=="true"),None)))
 tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").casefold()=="allow" and n.get("enabled")=="true"),None)))
 node("Projekt: BobQA")
 q="Sprawdz kanal alfa PNG w pliku alpha.png";send_exact(q);node(counts);_,answer=last_turn(counts,submitted=q);assert box in answer
 capture("pngstream069-good")
 q="Sprawdz kanal alfa PNG w pliku bad.png";send_exact(q);node("Nie potwierdziłem kanału alfa");last_turn("Nie potwierdziłem kanału alfa",submitted=q);capture("pngstream069-held")
 for name,data in files.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)==data
 print("PASS actual Android UI 1024² RGBA alpha counts",counts,box,"malformed held and source unchanged")
finally:adb("shell","am","force-stop",pkg)
