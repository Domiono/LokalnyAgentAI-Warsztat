"""Actual Android SAF crash log scan, exact report/evidence and source preserved."""
import os,sys,time,json,re,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from crash_scan_fixture069 import cases
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python/tests"))
from crash_compare_reference069 import report,scan
from android_controls import adb,node,tap,dump,wait_for,capture,last_turn,OUT
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";dest="/sdcard/Documents/BobQA"
fs=cases();files={n:fs[n] for n in ("old.log","new.log","key.log","binary.log")}
expected=report(files["old.log"].decode("utf-8-sig"),files["new.log"].decode("utf-8-sig"))
ids=[i for i,(count,_) in enumerate(scan(files["new.log"].decode("utf-8-sig"))[1]) if count]
adb("shell","mkdir","-p",dest)
for name,body in files.items():
 p=OUT/name;p.write_bytes(body);adb("push",str(p),dest+"/"+name)
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
def history():
 prefs=ET.fromstring(adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml"))
 return json.loads(prefs.find("string[@name='chat_history']").text)
def send(q,answer,label,exact=False):
 send_exact(q);node(answer.split("\n")[0]);last_turn(answer,submitted=q,exact=exact);capture("crashscan069-"+label)
 return history()[-1]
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
 row=send("Porownaj awarie w logach old.log i new.log",expected,"good",True)
 assert row["anchor"]["scope"]=="crashcompare062" and row["anchor"]["crash_categories062"]==ids and "trace " not in row["content"]
 row=send("Porownaj awarie w logach old.log i key.log","Wybierz dwa różne pliki","key")
 assert "crash_categories062" not in row.get("anchor",{})
 row=send("Porownaj awarie w logach old.log i binary.log","Wybierz dwa różne pliki","binary")
 assert "crash_categories062" not in row.get("anchor",{})
 for name,body in files.items():assert adb("exec-out","cat",dest+"/"+name)==body
 print("PASS Android actual SAF large log report and category ids exactly old reference, private-marker/binary held, unchanged originals")
finally:adb("shell","am","force-stop",pkg)
