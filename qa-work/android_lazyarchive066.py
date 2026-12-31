"""Actual Android SAF export of a real synthetic ZIP, verify exact original bytes."""
import os,time,json,hashlib,io,zipfile,xml.etree.ElementTree as ET
from android_controls import adb,node,tap,capture,wait_for
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def private(*args):return adb("shell","run-as",pkg,*args)
def paths():
 return [x for x in adb("shell","find","/sdcard/Download","/sdcard/Documents","-name","BobQA066-lazy-export.zip").decode().splitlines() if x.startswith("/sdcard/")]
adb("shell","am","force-stop",pkg)
private("mkdir","-p","files")
private("touch","files/qa-lazyarchive066")
private("rm","-f","files/qa-lazyarchive-seeded066")
for path in paths():adb("shell","rm","-f",path)
try:
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");time.sleep(8)
 node("QA syntetyczne archiwum")
 raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml")
 history=json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
 name=history[-1]["archive"]
 source=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)
 assert 7*1024*1024<len(source)<=8*1024*1024 and hashlib.sha256(source).hexdigest()+".zip"==name
 with zipfile.ZipFile(io.BytesIO(source)) as z:
  assert z.namelist()==["synthetic_payload.bin"] and z.getinfo("synthetic_payload.bin").file_size==7*1024*1024
  assert z.testzip() is None
 tap(node("Zapisz model 3D (ZIP)"))
 save=wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("enabled")=="true" and n.get("text","").upper() in ("SAVE","ZAPISZ")),None))
 capture("lazymedia066-save-dialog");tap(save)
 node("Model zapisany.")
 found=paths();assert len(found)==1,found
 output=adb("exec-out","cat",found[0]);assert output==source and hashlib.sha256(output).hexdigest()+".zip"==name
 assert adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)==source
 capture("lazymedia066-exported")
 print("PASS Android actual chat SAF ZIP export",len(output),"bytes SHA256",hashlib.sha256(output).hexdigest(),"; exact source unchanged")
finally:
 private("rm","-f","files/qa-lazyarchive066","files/qa-lazyarchive-seeded066")
