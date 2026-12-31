"""Actual Android SAF UI: blocked temporary coder completion, real captured child stop, genuine prior goal checkpoint."""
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
adb("shell","am","force-stop",pkg);private("mkdir","-p","files");private("touch","files/qa-light-coder067");private("touch","files/qa-coder-inference-block068")
adb("shell","mkdir","-p",project)
original=b"def label(name):\n    return name.upper()\n"
local=Path("result/lightcoder067-example.py");local.parent.mkdir(exist_ok=True);local.write_bytes(original);adb("push",str(local),project+"/example.py")
for name,body in (("Dane.csv",b"Nazwa,Cena\na,3\n"),("Drugi.csv",b"Nazwa,Cena\na,5\n")):
 f=Path("result")/name;f.write_bytes(body);adb("push",str(f),project+"/"+name)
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
 turn("Chce sprawdzic strukture obu plikow Dane.csv i Drugi.csv.","2/2 ma odczyt")
 prior=prefs().find("string[@name='local_goal_checkpoint068']").text
 assert json.loads(prior)["phase"]=="done" and json.loads(prior)["next"]==2
 task="Zmien plik example.py: funkcja label ma zwracac nazwe malymi literami. Zachowaj nazwe funkcji."
 send_exact(task);await_trace("blocked coder actual child=true");button=node("Przerwij odpowiedź");capture("coderinf068-blocked")
 start=time.monotonic();tap(button);await_trace("blocked child exited=true");node("Zatrzymałem lokalny model programowania");last_turn("Zatrzymałem lokalny model programowania",submitted=task)
 assert time.monotonic()-start<15
 await_trace("restored bielik-15b-chat.gguf engine=null")
 assert trace().count("spawn model.gguf")==1 and "edit example.py" not in trace()
 assert prefs().find("string[@name='local_goal_checkpoint068']").text==prior
 assert prefs().find("string[@name='selected_model']").text=="bielik-15b-chat.gguf"
 assert adb("exec-out","cat",project+"/example.py")==original
 capture("coderinf068-stopped");private("rm","-f","files/qa-coder-inference-block068")
 turn("Napisz opis: Drugi tekst testowy.","QA gotowa odpowiedź rozmowy.")
 turn(task,"Przygotowałem poprawkę")
 await_trace("restored bielik-15b-chat.gguf engine=null")
 assert trace().count("spawn model.gguf")==2 and trace().count("spawn bielik-15b-chat.gguf")==1 and trace().count("edit example.py")==1,trace()
 assert prefs().find("string[@name='local_goal_checkpoint068']").text==prior
 assert prefs().find("string[@name='selected_model']").text=="bielik-15b-chat.gguf"
 assert adb("exec-out","cat",project+"/example.py")==original
 capture("coderinf068-restored")
 print("PASS actual Android UI stopped real blocked temporary coder child; exact prior verified goal checkpoint unchanged; same profile and explicit next coding task recover, original file unchanged")
except BaseException:
 Path("result/coderinf068-crash.txt").write_bytes(adb("logcat","-d","-b","crash","-b","main"));raise
finally:
 adb("shell","am","force-stop",pkg);private("rm","-f","files/qa-light-coder067","files/model.gguf","files/bielik-15b-chat.gguf","files/qa-coder-inference-block068")
