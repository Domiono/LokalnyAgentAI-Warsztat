"""Actual chat pressure safeguard with synthetic OS samples and real processes.
Do not treat as physical RAM-pressure measurement."""
import os,time,xml.etree.ElementTree as ET
from android_controls import adb,node,capture,send_text,last_turn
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
private("touch","files/qa-coldstart066","files/qa-coldready066","files/qa-pressure-sustained066")
private("rm","-f","files/qa-pressure-transient066","files/qa-coldspawn066")
adb("logcat","-c")
try:
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");time.sleep(8)
 before=profile()
 send_text("Napisz opis: Pierwszy tekst testowy.")
 await_trace("pressure stopped engine=null")
 node("dwa kolejne pomiary");last_turn("dwa kolejne pomiary","Napisz opis: Pierwszy tekst testowy.")
 trace=traces()
 assert "pressure sample=1 low=true" in trace and "pressure sample=2 low=true" in trace and "completion" not in trace
 capture("pressure066-sustained")
 private("rm","-f","files/qa-pressure-sustained066")
 private("touch","files/qa-pressure-transient066")
 send_text("Napisz opis: Drugi tekst testowy.")
 node("QA gotowa odpowiedź");last_turn("QA gotowa odpowiedź","Napisz opis: Drugi tekst testowy.")
 trace=traces()
 assert trace.count("spawn alive=true")==2 and trace.count("completion")==1 and "pressure sample=2 low=false" in trace
 assert profile()==before
 capture("pressure066-transient-recovery")
 print("PASS Android actual chat: two confirmed low-RAM samples stop cold child before inference; transient clears and next child completes; prior failure excluded; profile preserved (OS samples synthetic).")
finally:
 adb("shell","am","force-stop",pkg)
 private("rm","-f","files/qa-coldstart066","files/qa-coldready066","files/qa-coldspawn066","files/qa-cold-model.gguf","files/qa-pressure-sustained066","files/qa-pressure-transient066")
