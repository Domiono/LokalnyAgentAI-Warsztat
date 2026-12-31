"""Actual Android SAF streaming WAV diagnostics, exact reports and originals."""
import os,sys,time,json,re,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from wav_stream_fixture069 import cases
from wav_check055 import report
from android_controls import adb,node,tap,dump,wait_for,capture,last_turn,OUT
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";dest="/sdcard/Documents/BobQA"
fs=cases();files={n:fs[n] for n in ("large.wav","mono.wav","truncated.wav","trailing.wav")}
adb("shell","mkdir","-p",dest)
for name,body in files.items():
 p=OUT/name;p.write_bytes(body);adb("push",str(p),dest+"/"+name)
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
def send(q,expected,label):
 send_exact(q);node(expected);last_turn(expected,submitted=q);capture("wavstream069-"+label)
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
 tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").casefold()=="allow" and n.get("enabled")=="true"),None)));node("Projekt: BobQA")
 for name in files:
  expected=report(files[name]).split("\n")[0] if name in ("large.wav","mono.wav") else "Nie potwierdziłem WAV"
  send("Sprawdz dzwiek w pliku "+name,expected,name[:-4])
 for name,body in files.items():assert adb("exec-out","cat",dest+"/"+name)==body
 print("PASS Android SAF large streaming PCM report, mono, truncated/trailing held and exact originals")
finally:adb("shell","am","force-stop",pkg)
