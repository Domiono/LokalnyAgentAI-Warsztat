"""Actual chat user can stop cold model loading before synthetic health ready."""
import os,time,re,xml.etree.ElementTree as ET
from android_controls import adb,node,tap,capture,send_text,last_turn
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def private(*args):return adb("shell","run-as",pkg,*args)
def traces():return adb("logcat","-d","-s","BobColdQA:I").decode()
def await_trace(text,timeout=20):
 until=time.monotonic()+timeout
 while time.monotonic()<until:
  if text in traces():return
  time.sleep(.2)
 raise AssertionError(traces())
def profile():
 raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml")
 r=ET.fromstring(raw);n=r.find("string[@name='selected_model']")
 return n.text if n is not None else None
adb("shell","am","force-stop",pkg)
private("mkdir","-p","files")
private("touch","files/qa-coldstart066")
private("rm","-f","files/qa-coldready066","files/qa-coldspawn066")
adb("logcat","-c")
try:
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");time.sleep(8)
 before=profile()
 send_text("Napisz opis: Pierwszy tekst testowy.")
 await_trace("spawn alive=true")
 btn=node("Przerwij ładowanie modelu");capture("cold066-loading")
 now=time.monotonic();tap(btn)
 await_trace("stopped engine=null")
 node("Odpowiedź przerwana.");last_turn("Odpowiedź przerwana.","Napisz opis: Pierwszy tekst testowy.")
 assert time.monotonic()-now<12
 assert "completion" not in traces()
 capture("cold066-stopped")
 private("touch","files/qa-coldready066")
 send_text("Napisz opis: Drugi tekst testowy.")
 node("QA gotowa odpowiedź");last_turn("QA gotowa odpowiedź","Napisz opis: Drugi tekst testowy.")
 assert traces().count("spawn alive=true")==2 and traces().count("completion")==1
 assert profile()==before
 capture("cold066-resumed")
 print("PASS Android actual chat: cold-load stopped real child before readiness; next child completes; prior interrupted prompt excluded and selected profile preserved.")
finally:
 adb("shell","am","force-stop",pkg)
 private("rm","-f","files/qa-coldstart066","files/qa-coldready066","files/qa-coldspawn066","files/qa-cold-model.gguf")
