"""Actual Android UI + actual PBR calculation, synthetic owned process only."""
import os,time,xml.etree.ElementTree as ET
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from natural_chat import fold
from android_controls import adb,node,capture,last_turn
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def private(*a):return adb("shell","run-as",pkg,*a)
def trace():return adb("logcat","-d","-s","BobLightQA:I").decode()
def prefs():return ET.fromstring(adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml"))
adb("shell","am","force-stop",pkg);private("mkdir","-p","files");private("touch","files/qa-light-coder067");adb("logcat","-c")
try:
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
 def profile():return prefs().find("string[@name='selected_model']").text
 assert profile()=="bielik-15b-chat.gguf"
 def turn(q,expected):
  typed=fold(q);assert typed.isascii();send_exact(typed);node(expected);last_turn(expected,submitted=typed)
 turn("Napisz opis: Pierwszy tekst testowy.","QA gotowa odpowiedź rozmowy.")
 turn("Zrób materiał PBR drewna 256","256×256")
 assert "material boundary n=256 engine=true" in trace(),trace()
 capture("heavylocal068-small")
 turn("Zrób materiał PBR drewna 1024","1024×1024")
 assert "material boundary n=1024 engine=null" in trace() and trace().count("spawn bielik-15b-chat.gguf")==1,trace()
 assert profile()=="bielik-15b-chat.gguf";capture("heavylocal068-large")
 turn("Napisz opis: Drugi tekst testowy.","QA gotowa odpowiedź rozmowy.")
 assert trace().count("spawn bielik-15b-chat.gguf")==2 and profile()=="bielik-15b-chat.gguf",trace()
 capture("heavylocal068-restored");print(trace());print("PASS Android actual PBR UI 256 retained real child, 1024 released it, same profile restarted; synthetic model, not physical RAM test.")
except BaseException:
 Path("result/heavylocal068-crash.txt").write_bytes(adb("logcat","-d","-b","crash","-b","main"));raise
finally:
 adb("shell","am","force-stop",pkg);private("rm","-f","files/qa-light-coder067","files/model.gguf","files/bielik-15b-chat.gguf")
