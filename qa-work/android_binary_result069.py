"""Actual PBR chat creates private preview, restart preserves exact files."""
import os,re,time,json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,node,capture,last_turn
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def read(*a):return adb("exec-out","run-as",pkg,*a)
def snapshot():
 prefs=ET.fromstring(read("cat","shared_prefs/private_agent.xml"))
 h=json.loads(prefs.find("string[@name='chat_history']").text)
 row=h[-1];name=row["image"];assert re.fullmatch(r"[a-f0-9]{64}\.png",name)
 job=prefs.find("string[@name='last_material_id']").text
 assert re.fullmatch(r"[a-f0-9-]{36}",job)
 raw=read("cat","files/chat-previews/"+name)
 maps={k:read("cat","files/material-jobs/"+job+"/"+k) for k in ("basecolor.png","normal.png","roughness.png","height.png","report.json")}
 assert raw==maps["basecolor.png"] and hashlib.sha256(raw).hexdigest()+".png"==name
 return h,name,{k:hashlib.sha256(v).hexdigest() for k,v in maps.items()}
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
try:
 task="zrob material PBR drewna 1024";send_exact(task);node("1024×1024");last_turn("1024×1024",submitted=task)
 first=snapshot();capture("binaryresult069-saved")
 adb("shell","am","force-stop",pkg);adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("1024×1024")
 assert first==snapshot()
 capture("binaryresult069-reopened");print("PASS actual Android 1024 PBR generated preview SHA matches saved basecolor, all source maps/report and history exact after restart")
finally:adb("shell","am","force-stop",pkg)
