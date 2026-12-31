"""Actual Android SAF project, explicit code task with real synthetic child switch."""
import os,time,json,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,node,tap,capture,dump,wait_for,last_turn
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";project="/sdcard/Documents/BobQA"
def private(*a):return adb("shell","run-as",pkg,*a)
def trace():return adb("logcat","-d","-s","BobLightQA:I").decode()
def await_trace(text,timeout=20):
 until=time.monotonic()+timeout
 while time.monotonic()<until:
  if text in trace():return
  time.sleep(.2)
 raise AssertionError(trace())
def prefs():return ET.fromstring(adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml"))
adb("shell","am","force-stop",pkg);private("mkdir","-p","files");private("touch","files/qa-light-coder067")
adb("shell","mkdir","-p",project)
original=b"def label(name):\n    return name.upper()\n"
local=Path("result/lightcoder067-example.py");local.parent.mkdir(exist_ok=True);local.write_bytes(original);adb("push",str(local),project+"/example.py")
adb("logcat","-c")
try:
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
 assert prefs().find("string[@name='selected_model']").text=="bielik-15b-chat.gguf"
 for _ in range(4):
  if any("documentsui" in n.get("package","") for n in ET.fromstring(dump()).iter("node")):break
  tap(node("Projekt:"));time.sleep(3)
 tap(wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None)))
 tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)))
 node("Projekt: BobQA")
 def turn(q,expected):
  send_exact(q);node(expected);last_turn(expected,submitted=q)
 turn("Napisz opis: Pierwszy tekst testowy.","QA gotowa odpowiedź rozmowy.")
 turn("Zmien plik example.py: funkcja label ma zwracac nazwe malymi literami. Zachowaj nazwe funkcji.","Przygotowałem poprawkę")
 await_trace("restored bielik-15b-chat.gguf engine=null")
 assert adb("exec-out","cat",project+"/example.py")==original
 assert prefs().find("string[@name='selected_model']").text=="bielik-15b-chat.gguf"
 node("Zapisz poprawkę");capture("lightcoder067-proposal")
 turn("Napisz opis: Drugi tekst testowy.","QA gotowa odpowiedź rozmowy.")
 text=trace();assert text.count("spawn bielik-15b-chat.gguf")==2 and text.count("spawn model.gguf")==1 and text.count("edit example.py")==1,text
 assert prefs().find("string[@name='selected_model']").text=="bielik-15b-chat.gguf"
 assert adb("exec-out","cat",project+"/example.py")==original
 capture("lightcoder067-restored")
 print("PASS Android actual chat with synthetic 5GiB RAM and tiny verified file: explicit coding selects 3B temporary real child, proposal pending, actual profile restored, no source writes")
except BaseException:
 Path("result/lightcoder067-crash.txt").write_bytes(adb("logcat","-d","-b","crash","-b","main"));raise
finally:
 adb("shell","am","force-stop",pkg);private("rm","-f","files/qa-light-coder067","files/model.gguf","files/bielik-15b-chat.gguf")
