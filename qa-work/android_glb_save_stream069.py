"""Actual Android SAF project save from recent portable GLB, no overwrite."""
import os,sys,time,json,re,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from glb_save_stream_fixture069 import ui_source
from glb_alias_validation_fixture069 import Q,verify_bundle
from android_controls import adb,node,tap,dump,wait_for,capture,last_turn,OUT
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";dest="/sdcard/Documents/BobQA";raw=ui_source()
adb("shell","mkdir","-p",dest);p=OUT/"prop.glb";p.write_bytes(raw);adb("push",str(p),dest+"/prop.glb")
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
def history():
 prefs=ET.fromstring(adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml"))
 return json.loads(prefs.find("string[@name='chat_history']").text)
def send(q,expected,label):
 send_exact(q);node(expected);last_turn(expected,submitted=q);capture("glbsavestream069-"+label);return history()[-1]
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
 save="Zapisz ten model w projekcie jako Wlasny.glb"
 send(save,"Nie zapisałem modelu","no-prior")
 row=send(Q,"wyłącznie geometrię","prepared")
 source=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",source)
 archive=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+source);verify_bundle(archive,raw)
 send(save,"Zapisałem model w projekcie jako Wlasny.glb","saved")
 assert adb("exec-out","cat",dest+"/Wlasny.glb")==raw
 assert adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+source)==archive
 send(Q,"wyłącznie geometrię","prepared-again")
 send(save,"Nie nadpisałem istniejącego pliku","collision")
 assert adb("exec-out","cat",dest+"/Wlasny.glb")==raw
 assert adb("exec-out","cat",dest+"/prop.glb")==raw
 assert b"verified-save-069-" not in adb("shell","run-as",pkg,"ls","cache")
 print("PASS actual Android recent portable GLB save, exact original/destination bytes, no prior/collision held, private staging cleaned")
finally:adb("shell","am","force-stop",pkg)
