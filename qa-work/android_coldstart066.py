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
