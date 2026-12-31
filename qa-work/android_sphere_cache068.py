"""Actual PBR chat repeat reuses exact original artifact, no duplicate image files."""
import os,re,time,json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,node,last_turn,capture
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def journal():
 raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
def actual(name):
 raw=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)
 assert hashlib.sha256(raw).hexdigest()+".png"==name
 return raw
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
task="zrob material PBR drewna 1024";send_exact(task);node("1024×1024");last_turn("1024×1024",submitted=task)
original=journal()[-1];job=original["material_id"];maps={k:adb("exec-out","run-as",pkg,"cat","files/material-jobs/"+job+"/"+k) for k in ("basecolor.png","normal.png","roughness.png","height.png","report.json")}
task="pokaz ostatni material PBR na kuli z lewej";send_exact(task);node("Światło z lewej");last_turn("Światło z lewej",submitted=task);first=journal()[-1];assert "Odtworzyłem podgląd" not in first["content"]
png=actual(first["image"])
send_exact(task);node("Odtworzyłem podgląd");last_turn("Odtworzyłem podgląd",submitted=task);second=journal()[-1]
assert first["image"]==second["image"] and actual(second["image"])==png
assert all(adb("exec-out","run-as",pkg,"cat","files/material-jobs/"+job+"/"+k)==v for k,v in maps.items())
assert journal()[1]==original;capture("spherecache068-repeat")
print("PASS Android actual chat: same original material bytes, repeat exact cached PNG, history both results retained.")
