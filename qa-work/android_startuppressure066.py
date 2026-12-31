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
 # A fresh app may have no preferences file until the first history write.
 # Verify explicit absence inside run-as; do not treat malformed XML, generic
 # read errors or permissions failure as absence.
 import shlex
 path="shared_prefs/private_agent.xml"
 absent=b"QA_PREFS_ABSENT_066"
 command=f"if [ -f {path} ]; then cat {path}; elif [ ! -e {path} ]; then printf QA_PREFS_ABSENT_066; else exit 3; fi"
 raw=adb("exec-out","run-as",pkg,"sh","-c",shlex.quote(command))
 if raw==absent:return (None,None)
 r=ET.fromstring(raw)
 assert r.tag=="map"
 selected=r.findall("./*[@name='selected_model']")
 legacy=r.findall("./*[@name='use7b']")
 assert len(selected)<=1 and len(legacy)<=1
 if selected:assert selected[0].tag=="string"
 if legacy:assert legacy[0].tag=="boolean" and legacy[0].get("value") in ("true","false")
 return (("present",selected[0].text or "") if selected else None,("present",legacy[0].get("value")) if legacy else None)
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
