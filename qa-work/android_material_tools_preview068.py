"""Actual PBR generation and tools tab visibility, original material bytes retained."""
import os,re,time,json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,node,tap,capture,last_turn
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def private(*a):return adb("shell","run-as",pkg,*a)
def trace():return adb("logcat","-d","-s","BobMaterialPreviewQA:I").decode()
def await_event(text,offset=0):
 until=time.monotonic()+35
 while time.monotonic()<until:
  logs=trace()
  if text in logs[offset:]:return len(logs)
  time.sleep(.2)
 raise AssertionError(trace())
def prefs():return ET.fromstring(adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml"))
def snapshots():
 pr=prefs();job=pr.find("string[@name='last_material_id']").text
 assert re.fullmatch(r"[a-f0-9-]{36}",job)
 h=json.loads(pr.find("string[@name='chat_history']").text);row=next(r for r in reversed(h) if r.get("image"))
 name=row["image"];assert re.fullmatch(r"[a-f0-9]{64}\.png",name)
 media=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)
 maps={k:adb("exec-out","run-as",pkg,"cat","files/material-jobs/"+job+"/"+k) for k in ("basecolor.png","normal.png","roughness.png","height.png","report.json")}
 assert media==maps["basecolor.png"] and hashlib.sha256(media).hexdigest()+".png"==name
 return job,h,{k:hashlib.sha256(v).hexdigest() for k,v in maps.items()}
adb("shell","am","force-stop",pkg);private("mkdir","-p","files");private("touch","files/qa-materialpreview068")
adb("logcat","-c")
try:
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
 task="zrob material PBR drewna 1024";send_exact(task);node("1024×1024");last_turn("1024×1024",submitted=task)
 pos=await_event("select recycled=true attached=0 source=true");before=snapshots();capture("materialpreview068-hidden")
 tap(node("Narzędzia i ustawienia"));pos=await_event("select recycled=false attached=1048576 source=true",pos);capture("materialpreview068-visible")
 tap(node("Czat"));pos=await_event("suspend attached=0 source=true",pos)
 tap(node("Narzędzia i ustawienia"));pos=await_event("select recycled=false attached=1048576 source=true",pos)
 adb("shell","input","keyevent","KEYCODE_HOME");pos=await_event("suspend attached=0 source=true",pos)
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");pos=await_event("select recycled=false attached=1048576 source=true",pos)
 tap(node("Czat"));await_event("suspend attached=0 source=true",pos);assert snapshots()==before
 capture("materialpreview068-restored");print(trace());print("PASS Android actual PBR: hidden tools bitmap recycled/not attached; actual visible allocation 1MiB, tab/background reopening and original four map hashes unchanged.")
except BaseException:
 Path("result/materialpreview068-crash.txt").write_bytes(adb("logcat","-d","-b","crash","-b","main"));raise
finally:
 adb("shell","am","force-stop",pkg);private("rm","-f","files/qa-materialpreview068")
